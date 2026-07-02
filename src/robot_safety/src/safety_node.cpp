/**
 * safety_node.cpp
 * FR5  — Immediate stop on human detection (<200ms via 50ms timer)
 * FR6  — Prolonged danger mode after 10s
 * FR8  — Red LED + Buzzer on danger
 * FR10 — Logs critical events to file
 * NFR2 — Reaction time guaranteed by 50ms control loop
 */

#include <chrono>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "std_msgs/msg/bool.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;

class SafetyNode : public rclcpp::Node
{
public:
  SafetyNode()
  : Node("safety_node"),
    human_detected_(false),
    state_(State::NORMAL),
    human_event_count_(0)
  {
    // --- Publishers ---
    // Publishes to /safety_cmd_vel — cmd_vel_mux gives this highest priority
    cmd_vel_pub_ = this->create_publisher<geometry_msgs::msg::Twist>(
      "/safety_cmd_vel", 10);

    // Signal for indicators node (FR7, FR8)
    indicator_pub_ = this->create_publisher<std_msgs::msg::String>(
      "/safety_indicator", 10);

    // Signal for mission node — lets it know safety is active
    safety_active_pub_ = this->create_publisher<std_msgs::msg::Bool>(
      "/safety_active", 10);

    // --- Subscribers ---
    human_sub_ = this->create_subscription<std_msgs::msg::Bool>(
      "/human_detected", 10,
      std::bind(&SafetyNode::humanCallback, this, std::placeholders::_1));

    // --- Control loop at 50ms → max reaction time ≤ 50ms (well within NFR2 200ms) ---
    timer_ = this->create_wall_timer(
      50ms, std::bind(&SafetyNode::controlLoop, this));

    // Open log file (FR10)
    log_file_.open("/tmp/safety_events.log", std::ios::app);
    logEvent("SafetyNode started");

    RCLCPP_INFO(this->get_logger(), "Industrial Safety Node Started (50ms loop)");
  }

  ~SafetyNode()
  {
    if (log_file_.is_open()) {
      logEvent("SafetyNode shutdown");
      log_file_.close();
    }
  }

private:
  // ============================================================
  enum class State {
    NORMAL,          // No human detected
    EMERGENCY_STOP,  // Human detected, <10s  (FR5)
    PROLONGED_DANGER // Human present ≥10s    (FR6)
  };

  // ============================================================
  void humanCallback(const std_msgs::msg::Bool::SharedPtr msg)
  {
    bool prev = human_detected_;
    human_detected_ = msg->data;

    // Rising edge: record detection start time
    if (human_detected_ && !prev) {
      detection_start_time_ = this->now();
      human_event_count_++;
      RCLCPP_WARN(this->get_logger(),
        "⚠️  Human detected → EMERGENCY STOP (event #%d)", human_event_count_);
      logEvent("HUMAN_DETECTED — emergency stop initiated");
    }

    // Falling edge: human cleared
    if (!human_detected_ && prev) {
      double duration = (this->now() - detection_start_time_).seconds();
      RCLCPP_INFO(this->get_logger(),
        "✅ Human cleared (was present %.1fs)", duration);
      logEvent("HUMAN_CLEARED — resuming normal operation");
    }
  }

  // ============================================================
  void controlLoop()
  {
    switch (state_)
    {
      // ---- NORMAL ------------------------------------------------
      case State::NORMAL:
        if (human_detected_) {
          state_ = State::EMERGENCY_STOP;
        }
        publishSafetyActive(false);
        publishIndicator("NORMAL");
        break;

      // ---- EMERGENCY STOP ----------------------------------------
      case State::EMERGENCY_STOP:
        emergencyStop();
        publishSafetyActive(true);

        if (!human_detected_) {
          state_ = State::NORMAL;
        } else if ((this->now() - detection_start_time_).seconds() >= 10.0) {
          state_ = State::PROLONGED_DANGER;
          RCLCPP_ERROR(this->get_logger(),
            "🚨 PROLONGED HUMAN PRESENCE (>10s) → DANGER MODE");
          logEvent("PROLONGED_DANGER — LED red + buzzer activated");
        } else {
          publishIndicator("STOPPED");
        }
        break;

      // ---- PROLONGED DANGER (FR6) --------------------------------
      case State::PROLONGED_DANGER:
        emergencyStop();
        publishSafetyActive(true);
        activateDangerIndicators();   // FR8: red LED + buzzer

        if (!human_detected_) {
          state_ = State::NORMAL;
          RCLCPP_INFO(this->get_logger(), "✅ Danger cleared → NORMAL");
          logEvent("DANGER_CLEARED — returning to normal");
          publishIndicator("NORMAL");
        }
        break;
    }
  }

  // ============================================================
  void emergencyStop()
  {
    geometry_msgs::msg::Twist stop;
    // All fields default to 0.0 — robot stops completely
    cmd_vel_pub_->publish(stop);
  }

  void activateDangerIndicators()
  {
    // FR8 — Red LED + buzzer
    publishIndicator("RED_BLINK_BUZZER_ON");
  }

  void publishIndicator(const std::string & state_str)
  {
    std_msgs::msg::String msg;
    msg.data = state_str;
    indicator_pub_->publish(msg);
  }

  void publishSafetyActive(bool active)
  {
    std_msgs::msg::Bool msg;
    msg.data = active;
    safety_active_pub_->publish(msg);
  }

  // FR10 — Event logging
  void logEvent(const std::string & event)
  {
    if (!log_file_.is_open()) return;

    auto now = this->now();
    std::ostringstream oss;
    oss << "[" << now.seconds() << "] " << event << "\n";
    log_file_ << oss.str();
    log_file_.flush();
  }

  // --- ROS interfaces ---
  rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_pub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr indicator_pub_;
  rclcpp::Publisher<std_msgs::msg::Bool>::SharedPtr safety_active_pub_;
  rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr human_sub_;
  rclcpp::TimerBase::SharedPtr timer_;

  // --- State ---
  bool human_detected_;
  rclcpp::Time detection_start_time_;
  State state_;
  int human_event_count_;

  // --- FR10 Log file ---
  std::ofstream log_file_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<SafetyNode>());
  rclcpp::shutdown();
  return 0;
}
