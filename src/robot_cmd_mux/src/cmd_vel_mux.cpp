#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"

using namespace std::chrono_literals;

class CmdVelMux : public rclcpp::Node
{
public:
    CmdVelMux() : Node("cmd_vel_mux")
    {
        final_pub_ = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);

        safety_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
            "/safety_cmd_vel", 10,
            std::bind(&CmdVelMux::safetyCallback, this, std::placeholders::_1));

        teleop_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
            "/teleop_cmd_vel", 10,
            std::bind(&CmdVelMux::teleopCallback, this, std::placeholders::_1));

        nav_sub_ = this->create_subscription<geometry_msgs::msg::Twist>(
            "/nav_cmd_vel", 10,
            std::bind(&CmdVelMux::navCallback, this, std::placeholders::_1));

        timer_ = this->create_wall_timer(
            50ms, std::bind(&CmdVelMux::controlLoop, this));

        RCLCPP_INFO(this->get_logger(), "cmd_vel_mux started");
    }

private:

    void safetyCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
    {
        safety_msg_ = *msg;
        safety_active_ = true;
    }

    void teleopCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
    {
        teleop_msg_ = *msg;
        teleop_active_ = true;
    }

    void navCallback(const geometry_msgs::msg::Twist::SharedPtr msg)
    {
        nav_msg_ = *msg;
        nav_active_ = true;
    }

    void controlLoop()
    {
        geometry_msgs::msg::Twist output;

        if (safety_active_)
        {
            output = safety_msg_;
        }
        else if (teleop_active_)
        {
            output = teleop_msg_;
        }
        else if (nav_active_)
        {
            output = nav_msg_;
        }

        final_pub_->publish(output);

        safety_active_ = false;
        teleop_active_ = false;
        nav_active_ = false;
    }

    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr final_pub_;
    rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr safety_sub_;
    rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr teleop_sub_;
    rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr nav_sub_;
    rclcpp::TimerBase::SharedPtr timer_;

    geometry_msgs::msg::Twist safety_msg_;
    geometry_msgs::msg::Twist teleop_msg_;
    geometry_msgs::msg::Twist nav_msg_;

    bool safety_active_ = false;
    bool teleop_active_ = false;
    bool nav_active_ = false;
};

int main(int argc, char ** argv)
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<CmdVelMux>());
    rclcpp::shutdown();
    return 0;
}
