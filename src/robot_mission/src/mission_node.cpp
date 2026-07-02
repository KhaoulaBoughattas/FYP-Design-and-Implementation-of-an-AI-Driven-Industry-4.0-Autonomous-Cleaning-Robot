/**
 * mission_node.cpp
 * FR4  — Mission starts and ends at charging station (dock)
 * FR9  — Returns to dock when battery < 20%, stops if critical
 * FR10 — Logs all mission state transitions
 * NFR6 — Robust: handles interruptions and resumes when possible
 *
 * State machine:
 *   IDLE → CLEANING → RETURN_TO_DOCK → CHARGING → IDLE
 *                   ↘ SAFE_STOP (anytime safety_active=true)
 */

#include <chrono>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/float32.hpp"
#include "std_msgs/msg/bool.hpp"
#include "std_msgs/msg/string.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "geometry_msgs/msg/pose_stamped.hpp"

using namespace std::chrono_literals;

class MissionNode : public rclcpp::Node
{
public:
  MissionNode()
  : Node("mission_node"),
    battery_level_(100.0f),
    safety_active_(false),
    mission_requested_(false),
    coverage_complete_(false),
    state_(State::IDLE),
    prev_state_(State::IDLE)
  {
    // --- Dock position parameters (FR4, NFR5) ---
    this->declare_parameter("dock_x", 0.0);
    this->declare_parameter("dock_y", 0.0);
    dock_x_ = this->get_parameter("dock_x").as_double();
    dock_y_ = this->get_parameter("dock_y").as_double();

    // --- Subscribers ---
    battery_sub_ = this->create_subscription<std_msgs::msg::Float32>(
      "/battery_level", 10,
      std::bind(&MissionNode::batteryCallback, this, std::placeholders::_1));

    // FIX: subscribe to /safety_active (Bool) instead of parsing /safety_indicator string
    safety_sub_ = this->create_subscription<std_msgs::msg::Bool>(
      "/safety_active", 10,
      std::bind(&MissionNode::safetyCallback, this, std::placeholders::_1));

    mission_start_sub_ = this->create_subscription<std_msgs::msg::Bool>(
      "/mission_start", 10,
      std::bind(&MissionNode::missionStartCallback, this, std::placeholders::_1));

    coverage_done_sub_ = this->create_subscription<std_msgs::msg::Bool>(
      "/coverage_complete", 10,
      std::bind(&MissionNode::coverageDoneCallback, this, std::placeholders::_1));

    battery_event_sub_ = this->create_subscription<std_msgs::msg::String>(
      "/battery_event", 10,
      std::bind(&MissionNode::batteryEventCallback, this, std::placeholders::_1));

    // --- Publishers ---
    cleaning_pub_ = this->create_publisher<std_msgs::msg::Bool>(
      "/cleaning_motor_cmd", 10);

    state_pub_ = this->create_publisher<std_msgs::msg::String>(
      "/mission_state", 10);

    dock_pub_ = this->create_publisher<geometry_msgs::msg::PoseStamped>(
      "/goal_pose", 10);

    // Emergency stop channel (also used by safety node, but mission can stop too)
    nav_pub_ = this->create_publisher<geometry_msgs::msg::Twist>(
      "/nav_cmd_vel", 10);

    // Main FSM loop at 100ms
    timer_ = this->create_wall_timer(
      100ms, std::bind(&MissionNode::controlLoop, this));

    // FR10 log file
    log_file_.open("/tmp/mission_events.log", std::ios::app);
    logEvent("MissionNode started — dock=(" +
             std::to_string(dock_x_) + "," + std::to_string(dock_y_) + ")");

    // FR4: Start at dock — publish initial state
    publishState("IDLE");
    RCLCPP_INFO(this->get_logger(),
      "Mission Node Started — Dock at (%.2f, %.2f)", dock_x_, dock_y_);
  }

  ~MissionNode()
  {
    if (log_file_.is_open()) {
      logEvent("MissionNode shutdown");
      log_file_.close();
    }
  }

private:
  enum class State {
    IDLE,
    CLEANING,
    RETURN_TO_DOCK,
    CHARGING,
    SAFE_STOP
  };

  // ============================================================
  // CALLBACKS
  // ============================================================
  void batteryCallback(const std_msgs::msg::Float32::SharedPtr msg)
  {
    battery_level_ = msg->data;
  }

  void safetyCallback(const std_msgs::msg::Bool::SharedPtr msg)
  {
    safety_active_ = msg->data;
  }

  void missionStartCallback(const std_msgs::msg::Bool::SharedPtr msg)
  {
    mission_requested_ = msg->data;
    if (msg->data) {
      RCLCPP_INFO(this->get_logger(), "Mission START requested");
      logEvent("MISSION_START_REQUESTED");
    }
  }

  void coverageDoneCallback(const std_msgs::msg::Bool::SharedPtr msg)
  {
    coverage_complete_ = msg->data;
    if (coverage_complete_) {
      RCLCPP_INFO(this->get_logger(), "Coverage reported complete");
      logEvent("COVERAGE_COMPLETE_RECEIVED");
    }
  }

  void batteryEventCallback(const std_msgs::msg::String::SharedPtr msg)
  {
    if (msg->data == "BATTERY_LOW" && state_ == State::CLEANING) {
      RCLCPP_WARN(this->get_logger(), "Battery low — interrupting cleaning");
      logEvent("MISSION_INTERRUPTED — battery low");
    }
    if (msg->data == "BATTERY_CRITICAL") {
      RCLCPP_ERROR(this->get_logger(), "Battery CRITICAL — forcing return to dock");
      logEvent("MISSION_EMERGENCY_DOCK — battery critical");
      state_ = State::RETURN_TO_DOCK;
    }
  }

  // ============================================================
  // MAIN FSM
  // ============================================================
  void controlLoop()
  {
    // Detect state changes for logging (FR10)
    if (state_ != prev_state_) {
      logEvent("STATE_CHANGE: " + stateToString(prev_state_) +
               " → " + stateToString(state_));
      prev_state_ = state_;
    }

    switch (state_)
    {
      // ---- IDLE ------------------------------------------------
      case State::IDLE:
        publishState("IDLE");
        stopCleaning();

        if (safety_active_) {
          state_ = State::SAFE_STOP;
        } else if (mission_requested_ && battery_level_ > 20.0f) {
          mission_requested_ = false;
          coverage_complete_ = false;
          state_ = State::CLEANING;
          RCLCPP_INFO(this->get_logger(), "Mission starting from dock");
          logEvent("MISSION_STARTED");
        } else if (mission_requested_ && battery_level_ <= 20.0f) {
          RCLCPP_WARN(this->get_logger(),
            "Mission rejected — battery too low (%.1f%%)", battery_level_);
          mission_requested_ = false;
        }
        break;

      // ---- CLEANING --------------------------------------------
      case State::CLEANING:
        publishState("CLEANING");
        startCleaning();

        if (safety_active_) {
          state_ = State::SAFE_STOP;
        } else if (battery_level_ < 20.0f) {
          // FR9: Return to dock if battery < 20%
          state_ = State::RETURN_TO_DOCK;
        } else if (coverage_complete_) {
          state_ = State::RETURN_TO_DOCK;
        }
        break;

      // ---- RETURN TO DOCK (FR4) --------------------------------
      case State::RETURN_TO_DOCK:
        publishState("RETURN_TO_DOCK");
        stopCleaning();
        returnToDock();

        if (safety_active_) {
          state_ = State::SAFE_STOP;
        } else if (battery_level_ >= 95.0f) {
          // Assume we're docked and charging
          state_ = State::CHARGING;
        }
        break;

      // ---- CHARGING --------------------------------------------
      case State::CHARGING:
        publishState("CHARGING");
        stopCleaning();

        if (battery_level_ >= 100.0f) {
          RCLCPP_INFO(this->get_logger(), "Battery full — returning to IDLE");
          logEvent("BATTERY_FULL — mission complete");
          state_ = State::IDLE;
        }
        break;

      // ---- SAFE STOP (FR5/FR6) ---------------------------------
      case State::SAFE_STOP:
        publishState("SAFE_STOP");
        stopCleaning();
        stopRobot();

        if (!safety_active_) {
          // FR4: After safety clears, return to dock for safety
          RCLCPP_INFO(this->get_logger(),
            "Safety cleared → returning to dock");
          logEvent("SAFETY_CLEARED — returning to dock");
          state_ = State::RETURN_TO_DOCK;
        }
        break;
    }
  }

  // ============================================================
  // ACTIONS
  // ============================================================
  void startCleaning()
  {
    std_msgs::msg::Bool msg;
    msg.data = true;
    cleaning_pub_->publish(msg);
  }

  void stopCleaning()
  {
    std_msgs::msg::Bool msg;
    msg.data = false;
    cleaning_pub_->publish(msg);
  }

  // FR4: Send robot to charging station
  void returnToDock()
  {
    geometry_msgs::msg::PoseStamped goal;
    goal.header.frame_id = "map";
    goal.header.stamp = this->now();
    goal.pose.position.x = dock_x_;
    goal.pose.position.y = dock_y_;
    goal.pose.orientation.w = 1.0;
    dock_pub_->publish(goal);

    RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
      "Navigating to dock at (%.2f, %.2f)", dock_x_, dock_y_);
  }

  void stopRobot()
  {
    geometry_msgs::msg::Twist stop;
    nav_pub_->publish(stop);
  }

  void publishState(const std::string & state_name)
  {
    std_msgs::msg::String msg;
    msg.data = state_name;
    state_pub_->publish(msg);
  }

  std::string stateToString(State s) {
    switch (s) {
      case State::IDLE:           return "IDLE";
      case State::CLEANING:       return "CLEANING";
      case State::RETURN_TO_DOCK: return "RETURN_TO_DOCK";
      case State::CHARGING:       return "CHARGING";
      case State::SAFE_STOP:      return "SAFE_STOP";
      default:                    return "UNKNOWN";
    }
  }

  void logEvent(const std::string & event)
  {
    if (!log_file_.is_open()) return;
    std::ostringstream oss;
    oss << "[" << this->now().seconds() << "] battery="
        << battery_level_ << "% " << event << "\n";
    log_file_ << oss.str();
    log_file_.flush();

    // Also publish for FR10 centralized logging
    std_msgs::msg::String emsg;
    emsg.data = event;
    // (could publish to /mission_event if needed)
  }

  // --- ROS interfaces ---
  rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr battery_sub_;
  rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr safety_sub_;
  rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr mission_start_sub_;
  rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr coverage_done_sub_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr battery_event_sub_;

  rclcpp::Publisher<std_msgs::msg::Bool>::SharedPtr cleaning_pub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr state_pub_;
  rclcpp::Publisher<geometry_msgs::msg::PoseStamped>::SharedPtr dock_pub_;
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr nav_pub_;

  rclcpp::TimerBase::SharedPtr timer_;

  // --- State ---
  float battery_level_;
  bool safety_active_;
  bool mission_requested_;
  bool coverage_complete_;
  State state_;
  State prev_state_;
  double dock_x_, dock_y_;

  std::ofstream log_file_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<MissionNode>());
  rclcpp::shutdown();
  return 0;
}
