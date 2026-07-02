/**
 * coverage_node.cpp — Open Hall Boustrophedon Coverage
 * Real Leoni factory: open 40x30m hall, robot navigates freely
 * between machines using Nav2 for obstacle avoidance
 */
#include <chrono>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include <vector>
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp"
#include "nav2_msgs/action/navigate_to_pose.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "std_msgs/msg/bool.hpp"
#include "std_msgs/msg/float32.hpp"
#include "std_msgs/msg/string.hpp"

using namespace std::chrono_literals;
using NavigateToPose = nav2_msgs::action::NavigateToPose;
using GoalHandleNav  = rclcpp_action::ClientGoalHandle<NavigateToPose>;

class CoverageNode : public rclcpp::Node
{
public:
  CoverageNode()
  : Node("coverage_node"),
    idx_(0), covered_(0),
    active_(false), complete_(false),
    in_progress_(false), nav2_ready_(false),
    last_milestone_(-1)
  {
    this->declare_parameter("hall_width",  39.0);
    this->declare_parameter("hall_height", 29.0);
    this->declare_parameter("row_spacing",  2.0); // wider spacing for open hall
    this->declare_parameter("dock_x",  1.5);
    this->declare_parameter("dock_y",  1.5);

    double W  = this->get_parameter("hall_width").as_double();
    double H  = this->get_parameter("hall_height").as_double();
    double sp = this->get_parameter("row_spacing").as_double();
    dock_x_   = this->get_parameter("dock_x").as_double();
    dock_y_   = this->get_parameter("dock_y").as_double();

    nav_client_ = rclcpp_action::create_client<NavigateToPose>(
      this, "navigate_to_pose");

    pct_pub_  = this->create_publisher<std_msgs::msg::Float32>(
      "/coverage_percentage", 10);
    done_pub_ = this->create_publisher<std_msgs::msg::Bool>(
      "/coverage_complete", 10);
    ev_pub_   = this->create_publisher<std_msgs::msg::String>(
      "/mission_event", 10);

    mission_sub_ = this->create_subscription<std_msgs::msg::String>(
      "/mission_state", 10,
      std::bind(&CoverageNode::missionCb, this, std::placeholders::_1));

    buildPath(W, H, sp);
    total_ = wps_.size();

    timer_     = this->create_wall_timer(500ms,
      std::bind(&CoverageNode::loop, this));
    nav_timer_ = this->create_wall_timer(2s,
      std::bind(&CoverageNode::checkNav2, this));

    log_.open("/tmp/coverage_events.log", std::ios::app);
    RCLCPP_INFO(this->get_logger(),
      "✅ Open hall coverage — %zu waypoints, %.0fx%.0fm hall",
      total_, W, H);
    RCLCPP_INFO(this->get_logger(),
      "Waiting for Nav2 + mission_state=CLEANING...");
  }

  ~CoverageNode()
  {
    log_.close();
  }

private:
  struct WP { double x, y; };

  void buildPath(double W, double H, double sp)
  {
    wps_.clear();
    // Start 2m from walls, end 2m from walls (avoid collisions)
    double x0 = 2.0, x1 = W - 1.0;
    double y0 = 2.0, y1 = H - 1.0;
    int row = 0;
    for (double y = y0; y <= y1; y += sp, row++) {
      if (row % 2 == 0) {
        for (double x = x0; x <= x1; x += sp) wps_.push_back({x, y});
      } else {
        for (double x = x1; x >= x0; x -= sp) wps_.push_back({x, y});
      }
    }
  }

  void checkNav2()
  {
    if (nav2_ready_) { nav_timer_->cancel(); return; }
    if (nav_client_->action_server_is_ready()) {
      nav2_ready_ = true; nav_timer_->cancel();
      RCLCPP_INFO(this->get_logger(), "✅ Nav2 ready!");
    } else {
      RCLCPP_INFO_THROTTLE(this->get_logger(), *this->get_clock(),
        5000, "⏳ Waiting for Nav2...");
    }
  }

  void missionCb(const std_msgs::msg::String::SharedPtr msg)
  {
    bool was = active_;
    active_ = (msg->data == "CLEANING");
    if (active_ && !was) {
      RCLCPP_INFO(this->get_logger(), "🚀 Autonomous coverage STARTED");
      idx_ = 0; covered_ = 0; complete_ = false; in_progress_ = false;
    }
    if (!active_ && was && !complete_) {
      if (in_progress_) { nav_client_->async_cancel_all_goals(); in_progress_ = false; }
    }
  }

  void loop()
  {
    if (!active_ || complete_ || !nav2_ready_ || in_progress_) return;
    if (idx_ >= wps_.size()) { finish(); return; }
    send(wps_[idx_].x, wps_[idx_].y);
  }

  void send(double x, double y)
  {
    if (!nav_client_->action_server_is_ready()) return;
    NavigateToPose::Goal g;
    g.pose.header.frame_id = "map";
    g.pose.header.stamp = this->now();
    g.pose.pose.position.x = x;
    g.pose.pose.position.y = y;
    g.pose.pose.orientation.w = 1.0;
    auto opts = rclcpp_action::Client<NavigateToPose>::SendGoalOptions();
    opts.goal_response_callback =
      [this, x, y](const GoalHandleNav::SharedPtr & h) {
        if (!h) { in_progress_ = false; idx_++; }
        else RCLCPP_INFO(this->get_logger(),
          "🤖 → (%.1f,%.1f) [%zu/%zu]", x, y, idx_+1, total_);
      };
    opts.result_callback =
      [this, x, y](const GoalHandleNav::WrappedResult & r) {
        in_progress_ = false;
        if (r.code == rclcpp_action::ResultCode::SUCCEEDED) {
          covered_++; idx_++;
          float pct = 100.0f * covered_ / total_;
          std_msgs::msg::Float32 m; m.data = pct; pct_pub_->publish(m);
          int ms = (int)(pct/10)*10;
          if (ms != last_milestone_ && ms > 0) { last_milestone_ = ms;
            RCLCPP_INFO(this->get_logger(), "📊 Coverage: %d%%", ms); }
          RCLCPP_INFO(this->get_logger(),
            "✅ %zu/%zu (%.0f%%)", covered_, total_, (double)pct);
        } else { idx_++; }
      };
    nav_client_->async_send_goal(g, opts);
    in_progress_ = true;
  }

  void finish()
  {
    complete_ = true; active_ = false;
    RCLCPP_INFO(this->get_logger(),
      "🏁 Coverage COMPLETE — returning to dock");
    send(dock_x_, dock_y_);
    std_msgs::msg::Bool d; d.data = true; done_pub_->publish(d);
    std_msgs::msg::String e; e.data = "COVERAGE_COMPLETE";
    ev_pub_->publish(e);
  }

  rclcpp_action::Client<NavigateToPose>::SharedPtr nav_client_;
  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr mission_sub_;
  rclcpp::Publisher<std_msgs::msg::Float32>::SharedPtr pct_pub_;
  rclcpp::Publisher<std_msgs::msg::Bool>::SharedPtr done_pub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr ev_pub_;
  rclcpp::TimerBase::SharedPtr timer_, nav_timer_;
  std::vector<WP> wps_;
  size_t idx_, covered_, total_;
  bool active_, complete_, in_progress_, nav2_ready_;
  int last_milestone_;
  double dock_x_, dock_y_;
  std::ofstream log_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::executors::MultiThreadedExecutor exec;
  auto node = std::make_shared<CoverageNode>();
  exec.add_node(node);
  exec.spin();
  rclcpp::shutdown();
  return 0;
}
