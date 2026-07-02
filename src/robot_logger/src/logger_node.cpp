/**
 * logger_node.cpp
 * FR10 — Continuous position + event logging
 *
 * Logs to ~/cleaning_robot_ws/logs/:
 *   positions_TIMESTAMP.csv  — x, y, yaw, battery every 100ms
 *   events_TIMESTAMP.csv     — mission events, human detections, safety stops
 *   coverage_TIMESTAMP.csv   — which grid cells were visited
 */

#include <chrono>
#include <cmath>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <memory>
#include <sstream>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "std_msgs/msg/float32.hpp"
#include "std_msgs/msg/bool.hpp"
#include "std_msgs/msg/string.hpp"
#include "tf2/LinearMath/Quaternion.h"
#include "tf2/LinearMath/Matrix3x3.h"

using namespace std::chrono_literals;

class LoggerNode : public rclcpp::Node
{
public:
  LoggerNode()
  : Node("logger_node"),
    battery_(100.0f),
    human_detected_(false),
    mission_state_("IDLE"),
    pos_count_(0)
  {
    // Create log directory
    log_dir_ = std::string(getenv("HOME")) + "/cleaning_robot_ws/logs/";
    std::system(("mkdir -p " + log_dir_).c_str());

    // Timestamped filenames so each run gets its own files
    auto now = std::chrono::system_clock::now();
    auto t = std::chrono::system_clock::to_time_t(now);
    std::ostringstream ts;
    ts << std::put_time(std::localtime(&t), "%Y%m%d_%H%M%S");
    std::string stamp = ts.str();

    // Open CSV files
    pos_file_.open(log_dir_ + "positions_" + stamp + ".csv");
    pos_file_ << "timestamp_sec,x_m,y_m,yaw_deg,battery_pct,mission_state,human_detected\n";

    event_file_.open(log_dir_ + "events_" + stamp + ".csv");
    event_file_ << "timestamp_sec,event_type,value\n";

    RCLCPP_INFO(this->get_logger(), "Logger started — writing to %s", log_dir_.c_str());
    RCLCPP_INFO(this->get_logger(), "  positions_%s.csv", stamp.c_str());
    RCLCPP_INFO(this->get_logger(), "  events_%s.csv",    stamp.c_str());

    // Subscribers
    odom_sub_ = this->create_subscription<nav_msgs::msg::Odometry>(
      "/odom", 10,
      std::bind(&LoggerNode::odomCallback, this, std::placeholders::_1));

    battery_sub_ = this->create_subscription<std_msgs::msg::Float32>(
      "/battery_level", 10,
      std::bind(&LoggerNode::batteryCallback, this, std::placeholders::_1));

    human_sub_ = this->create_subscription<std_msgs::msg::Bool>(
      "/human_detected", 10,
      std::bind(&LoggerNode::humanCallback, this, std::placeholders::_1));

    mission_sub_ = this->create_subscription<std_msgs::msg::String>(
      "/mission_state", 10,
      std::bind(&LoggerNode::missionCallback, this, std::placeholders::_1));

    coverage_sub_ = this->create_subscription<std_msgs::msg::Float32>(
      "/coverage_percentage", 10,
      std::bind(&LoggerNode::coverageCallback, this, std::placeholders::_1));

    safety_sub_ = this->create_subscription<std_msgs::msg::String>(
      "/safety_indicator", 10,
      std::bind(&LoggerNode::safetyCallback, this, std::placeholders::_1));

    // Log position every 100ms
    timer_ = this->create_wall_timer(
      100ms, std::bind(&LoggerNode::logPosition, this));

    // Print summary every 30s
    summary_timer_ = this->create_wall_timer(
      30s, std::bind(&LoggerNode::printSummary, this));
  }

  ~LoggerNode()
  {
    logEvent("LOGGER_SHUTDOWN", std::to_string(pos_count_) + "_positions_logged");
    RCLCPP_INFO(this->get_logger(),
      "Logger shutdown — %zu positions logged to %s", pos_count_, log_dir_.c_str());
    pos_file_.close();
    event_file_.close();
  }

private:
  void odomCallback(const nav_msgs::msg::Odometry::SharedPtr msg)
  {
    current_x_ = msg->pose.pose.position.x;
    current_y_ = msg->pose.pose.position.y;

    // Convert quaternion to yaw
    tf2::Quaternion q(
      msg->pose.pose.orientation.x,
      msg->pose.pose.orientation.y,
      msg->pose.pose.orientation.z,
      msg->pose.pose.orientation.w);
    tf2::Matrix3x3 m(q);
    double roll, pitch, yaw;
    m.getRPY(roll, pitch, yaw);
    current_yaw_ = yaw * 180.0 / M_PI; // degrees
  }

  void batteryCallback(const std_msgs::msg::Float32::SharedPtr msg)
  {
    float prev = battery_;
    battery_ = msg->data;
    // Log battery threshold events
    if (prev >= 20.0f && battery_ < 20.0f) logEvent("BATTERY_LOW", "20pct");
    if (prev >= 5.0f  && battery_ < 5.0f)  logEvent("BATTERY_CRITICAL", "5pct");
  }

  void humanCallback(const std_msgs::msg::Bool::SharedPtr msg)
  {
    bool prev = human_detected_;
    human_detected_ = msg->data;
    if (human_detected_ && !prev) {
      logEvent("HUMAN_DETECTED",
        "x=" + std::to_string(current_x_) + " y=" + std::to_string(current_y_));
    }
    if (!human_detected_ && prev) {
      logEvent("HUMAN_CLEARED", "");
    }
  }

  void missionCallback(const std_msgs::msg::String::SharedPtr msg)
  {
    if (msg->data != mission_state_) {
      logEvent("MISSION_STATE", msg->data);
      mission_state_ = msg->data;
    }
  }

  void coverageCallback(const std_msgs::msg::Float32::SharedPtr msg)
  {
    // Log every 10% milestone
    int pct = static_cast<int>(msg->data);
    if (pct % 10 == 0 && pct != last_coverage_milestone_) {
      logEvent("COVERAGE_MILESTONE", std::to_string(pct) + "pct");
      last_coverage_milestone_ = pct;
    }
  }

  void safetyCallback(const std_msgs::msg::String::SharedPtr msg)
  {
    if (msg->data == "RED_BLINK_BUZZER_ON" && !danger_active_) {
      logEvent("DANGER_MODE_ACTIVATED",
        "x=" + std::to_string(current_x_) + " y=" + std::to_string(current_y_));
      danger_active_ = true;
    } else if (msg->data != "RED_BLINK_BUZZER_ON" && danger_active_) {
      logEvent("DANGER_MODE_CLEARED", "");
      danger_active_ = false;
    }
  }

  void logPosition()
  {
    if (!pos_file_.is_open()) return;

    double t = this->now().seconds();
    pos_file_ << std::fixed << std::setprecision(3)
              << t << ","
              << current_x_ << ","
              << current_y_ << ","
              << current_yaw_ << ","
              << battery_ << ","
              << mission_state_ << ","
              << (human_detected_ ? "1" : "0") << "\n";

    pos_file_.flush();
    pos_count_++;
  }

  void logEvent(const std::string & type, const std::string & value)
  {
    if (!event_file_.is_open()) return;
    double t = this->now().seconds();
    event_file_ << std::fixed << std::setprecision(3)
                << t << "," << type << "," << value << "\n";
    event_file_.flush();
    RCLCPP_INFO(this->get_logger(), "[EVENT] %s: %s", type.c_str(), value.c_str());
  }

  void printSummary()
  {
    RCLCPP_INFO(this->get_logger(),
      "Logger summary: %zu positions logged | pos=(%.2f, %.2f) | battery=%.1f%% | state=%s",
      pos_count_, current_x_, current_y_, battery_, mission_state_.c_str());
  }

  // ROS interfaces
  rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr odom_sub_;
  rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr battery_sub_;
  rclcpp::Subscription<std_msgs::msg::Bool>::SharedPtr human_sub_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr mission_sub_;
  rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr coverage_sub_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr safety_sub_;
  rclcpp::TimerBase::SharedPtr timer_;
  rclcpp::TimerBase::SharedPtr summary_timer_;

  // State
  double current_x_{0.0}, current_y_{0.0}, current_yaw_{0.0};
  float battery_;
  bool human_detected_;
  bool danger_active_{false};
  std::string mission_state_;
  size_t pos_count_;
  int last_coverage_milestone_{-1};

  // Files
  std::string log_dir_;
  std::ofstream pos_file_;
  std::ofstream event_file_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<LoggerNode>());
  rclcpp::shutdown();
  return 0;
}
