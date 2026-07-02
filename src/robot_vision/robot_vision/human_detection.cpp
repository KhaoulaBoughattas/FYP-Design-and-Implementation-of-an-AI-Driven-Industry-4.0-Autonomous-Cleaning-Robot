/**
 * human_detection.cpp
 * FR5 — Human Detection: detect human presence and publish /human_detected
 * FR6 — Triggers safety node to react within <200ms (NFR2)
 *
 * Detection strategy: simulates human detection using pixel analysis.
 * In a real deployment, replace with OpenCV HOG or a YOLO model.
 * Currently detects "human" when dominant color region is detected in
 * the center column of the image (simulating a person-shaped object).
 */

#include <chrono>
#include <memory>
#include <string>

#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/image.hpp"
#include "std_msgs/msg/bool.hpp"

using namespace std::chrono_literals;

class HumanDetectionNode : public rclcpp::Node
{
public:
  HumanDetectionNode()
  : Node("human_detection_node"),
    human_detected_(false),
    last_detection_time_(this->now()),
    frames_processed_(0)
  {
    // Subscribe to camera image (remapped in URDF to /camera/image_raw)
    image_sub_ = this->create_subscription<sensor_msgs::msg::Image>(
      "/camera/image_raw",
      rclcpp::SensorDataQoS(),   // Best-effort QoS for real-time sensor data
      std::bind(&HumanDetectionNode::imageCallback, this, std::placeholders::_1));

    // Publish human detection result
    human_pub_ = this->create_publisher<std_msgs::msg::Bool>(
      "/human_detected", 10);

    // Watchdog: if no image arrives for 1s, publish false (camera failure safety)
    watchdog_timer_ = this->create_wall_timer(
      500ms, std::bind(&HumanDetectionNode::watchdogCallback, this));

    RCLCPP_INFO(this->get_logger(), "Human Detection Node Started — subscribed to /camera/image_raw");
  }

private:
  // ============================================================
  // IMAGE CALLBACK — called every camera frame (~15 Hz)
  // Detection must complete fast enough to meet NFR2 (<200ms total)
  // ============================================================
  void imageCallback(const sensor_msgs::msg::Image::SharedPtr msg)
  {
    last_image_time_ = this->now();
    frames_processed_++;

    bool detected = false;

    // Guard: need a valid image
    if (msg->width == 0 || msg->height == 0 || msg->data.empty()) {
      RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
        "Received empty or invalid image frame");
      publishResult(false);
      return;
    }

    // -------------------------------------------------------
    // DETECTION LOGIC
    // Strategy: scan the center vertical strip (middle 20% of width).
    // Count pixels that are "skin-tone like" (R > G, R > B, R > 80).
    // If >5% of sampled pixels match, declare human detected.
    //
    // For simulation: Gazebo spawns a human model that appears as
    // a relatively warm-colored object. This simple heuristic works
    // in simulation. Replace with HOG/YOLO for real hardware.
    // -------------------------------------------------------

    const uint32_t width  = msg->width;
    const uint32_t height = msg->height;
    const std::string & encoding = msg->encoding;

    // Only handle RGB8 (matches URDF camera format R8G8B8)
    if (encoding != "rgb8" && encoding != "bgr8" && encoding != "RGB8" && encoding != "BGR8") {
      // Unsupported encoding — still publish false, don't crash
      RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 5000,
        "Unsupported image encoding: %s", encoding.c_str());
      publishResult(false);
      return;
    }

    bool is_bgr = (encoding == "bgr8" || encoding == "BGR8");

    // Center strip: columns from 40% to 60% of width
    uint32_t col_start = static_cast<uint32_t>(width * 0.40);
    uint32_t col_end   = static_cast<uint32_t>(width * 0.60);

    int64_t skin_pixels  = 0;
    int64_t total_pixels = 0;

    // Step through every other row for speed
    for (uint32_t row = 0; row < height; row += 2) {
      for (uint32_t col = col_start; col < col_end; col += 2) {
        size_t idx = (row * msg->step) + (col * 3);
        if (idx + 2 >= msg->data.size()) continue;

        uint8_t r, g, b;
        if (is_bgr) {
          b = msg->data[idx];
          g = msg->data[idx + 1];
          r = msg->data[idx + 2];
        } else {
          r = msg->data[idx];
          g = msg->data[idx + 1];
          b = msg->data[idx + 2];
        }

        total_pixels++;

        // Skin-tone heuristic (works in simulation for default human models)
        if (r > 80 && r > g && r > b && (r - g) > 15) {
          skin_pixels++;
        }
      }
    }

    if (total_pixels > 0) {
      double ratio = static_cast<double>(skin_pixels) / static_cast<double>(total_pixels);
      detected = (ratio > 0.05);  // 5% threshold

      if (detected && !human_detected_) {
        RCLCPP_WARN(this->get_logger(),
          "HUMAN DETECTED! (skin pixel ratio: %.1f%%)", ratio * 100.0);
      }
    }

    human_detected_ = detected;
    publishResult(detected);
  }

  // ============================================================
  // WATCHDOG — publishes false if camera stops sending frames
  // Prevents safety node from freezing in wrong state
  // ============================================================
  void watchdogCallback()
  {
    if (frames_processed_ == 0) {
      // Camera not yet started — normal at startup
      return;
    }

    auto time_since_last = (this->now() - last_image_time_).seconds();
    if (time_since_last > 1.0) {
      RCLCPP_WARN_THROTTLE(this->get_logger(), *this->get_clock(), 3000,
        "No camera image received for %.1fs — publishing human_detected=false", time_since_last);
      publishResult(false);
    }
  }

  void publishResult(bool detected)
  {
    std_msgs::msg::Bool msg;
    msg.data = detected;
    human_pub_->publish(msg);
  }

  // ROS interfaces
  rclcpp::Subscription<sensor_msgs::msg::Image>::SharedPtr image_sub_;
  rclcpp::Publisher<std_msgs::msg::Bool>::SharedPtr human_pub_;
  rclcpp::TimerBase::SharedPtr watchdog_timer_;

  // State
  bool human_detected_;
  rclcpp::Time last_detection_time_;
  rclcpp::Time last_image_time_;
  int64_t frames_processed_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<HumanDetectionNode>());
  rclcpp::shutdown();
  return 0;
}
