#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/string.hpp"

class IndicatorsNode : public rclcpp::Node
{
public:
    IndicatorsNode() : Node("indicators_node")
    {
        sub_ = this->create_subscription<std_msgs::msg::String>(
            "/safety_indicator", 10,
            std::bind(&IndicatorsNode::callback, this, std::placeholders::_1));

        RCLCPP_INFO(this->get_logger(), "Indicators Node Started");
    }

private:
    rclcpp::Subscription<std_msgs::msg::String>::SharedPtr sub_;

    void callback(const std_msgs::msg::String::SharedPtr msg)
    {
        if (msg->data == "RED_BLINK_BUZZER_ON")
        {
            RCLCPP_WARN(this->get_logger(), "🚨 DANGER MODE: LED RED + BUZZER");
        }
        else
        {
            RCLCPP_INFO(this->get_logger(), "Indicators Normal");
        }
    }
};

int main(int argc, char ** argv)
{
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<IndicatorsNode>());
    rclcpp::shutdown();
    return 0;
}
