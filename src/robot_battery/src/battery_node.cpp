/**
 * battery_node.cpp
 * FR9  — Continuous battery monitoring, return to station at <20%, stop if critical
 * FR10 — Logs battery events
 * NFR6 — Robust: handles edge cases, never goes below 0%
 */

#include <chrono>
#include <fstream>
#include <memory>
#include <sstream>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/float32.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;

class BatteryNode : public rclcpp::Node
{
public:
  BatteryNode()
  : Node("battery_node"),
    battery_(100.0f),
    is_charging_(false),
    low_battery_warned_(false),
    critical_warned_(false)
  {
    // Publisher: battery percentage (FR9)
    battery_pub_ = this->create_publisher<std_msgs::msg::Float32>(
      "/battery_level", 10);

    // Publisher: battery status events (FR10)
    event_pub_ = this->create_publisher<std_msgs::msg::String>(
      "/battery_event", 10);

    // Subscribe to charging status (set by mission node when docked)
    charging_sub_ = this->create_subscription<std_msgs::msg::String>(
      "/mission_state", 10,
      std::bind(&BatteryNode::missionStateCallback, this, std::placeholders::_1));

    // Update every 1 second
    // Drain rate: 0.05%/s → full battery lasts ~33 min (realistic for sim)
    timer_ = this->create_wall_timer(
      1s, std::bind(&BatteryNode::updateBattery, this));

    // Open log file (FR10)
    log_file_.open("/tmp/battery_events.log", std::ios::app);
    logEvent("BatteryNode started, battery=" + std::to_string(battery_) + "%");

    RCLCPP_INFO(this->get_logger(), "Battery Node Started — %.0f%%", battery_);
  }

  ~BatteryNode()
  {
    if (log_file_.is_open()) {
      logEvent("BatteryNode shutdown");
      log_file_.close();
    }
  }

private:
  void missionStateCallback(const std_msgs::msg::String::SharedPtr msg)
  {
    bool was_charging = is_charging_;
    is_charging_ = (msg->data == "CHARGING");

    if (is_charging_ && !was_charging) {
      RCLCPP_INFO(this->get_logger(), "🔋 Charging started");
      logEvent("CHARGING_STARTED");
    } else if (!is_charging_ && was_charging) {
      RCLCPP_INFO(this->get_logger(), "🔋 Charging stopped");
      logEvent("CHARGING_STOPPED");
    }
  }

  void updateBattery()
  {
    if (is_charging_) {
      // Charge at 0.5%/s → full charge in ~3 min (good for simulation)
      battery_ = std::min(100.0f, battery_ + 0.5f);
      if (battery_ >= 100.0f) {
        low_battery_warned_ = false;
        critical_warned_ = false;
      }
    } else {
      // Discharge at 0.05%/s
      battery_ = std::max(0.0f, battery_ - 0.05f);
    }

    // ---- Threshold events (FR9) ----
    if (!low_battery_warned_ && battery_ < 20.0f) {
      RCLCPP_WARN(this->get_logger(),
        "🔋 Battery LOW: %.1f%% — returning to station", battery_);
      logEvent("BATTERY_LOW — " + std::to_string(battery_) + "% — return to dock");
      publishEvent("BATTERY_LOW");
      low_battery_warned_ = true;
    }

    if (!critical_warned_ && battery_ < 5.0f) {
      RCLCPP_ERROR(this->get_logger(),
        "🔋 Battery CRITICAL: %.1f%% — stopping all operations", battery_);
      logEvent("BATTERY_CRITICAL — " + std::to_string(battery_) + "%");
      publishEvent("BATTERY_CRITICAL");
      critical_warned_ = true;
    }

    // Reset warning flags when charged back above threshold
    if (battery_ >= 25.0f) {
      low_battery_warned_ = false;
    }
    if (battery_ >= 10.0f) {
      critical_warned_ = false;
    }

    // Publish level every cycle
    std_msgs::msg::Float32 msg;
    msg.data = battery_;
    battery_pub_->publish(msg);

    // Throttled log to avoid flooding
    RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(), 10000,
      "🔋 Battery: %.1f%% [%s]", battery_, is_charging_ ? "CHARGING" : "DISCHARGING");
  }

  void publishEvent(const std::string & event)
  {
    std_msgs::msg::String msg;
    msg.data = event;
    event_pub_->publish(msg);
  }

  void logEvent(const std::string & event)
  {
    if (!log_file_.is_open()) return;
    std::ostringstream oss;
    oss << "[" << this->now().seconds() << "] " << event << "\n";
    log_file_ << oss.str();
    log_file_.flush();
  }

  // ROS interfaces
  rclcpp::Publisher<std_msgs::msg::Float32>::SharedPtr battery_pub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr event_pub_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr charging_sub_;
  rclcpp::TimerBase::SharedPtr timer_;

  // State
  float battery_;
  bool is_charging_;
  bool low_battery_warned_;
  bool critical_warned_;

  std::ofstream log_file_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<BatteryNode>());
  rclcpp::shutdown();
  return 0;
}
