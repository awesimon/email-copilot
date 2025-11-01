"""
高级邮件图工作流 - 使用消息过滤和条件边
基于AutoGen DiGraphBuilder的完整邮件处理系统
"""
import asyncio
from typing import Dict, Any, List, Callable
import json
import re

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import DiGraphBuilder, GraphFlow
from autogen_agentchat.conditions import MaxMessageTermination
from autogen_agentchat.ui import Console
from autogen_agentchat.messages import TextMessage

from llm.model_client import model_client
from tools.mail_tool import send_email


class EmailConditions:
    """邮件处理的条件判断类"""
    
    @staticmethod
    def is_personal_email(message) -> bool:
        """判断是否为个人邮件"""
        content = message.content if hasattr(message, 'content') else str(message)
        return any(keyword in content.lower() for keyword in [
            '"category": "personal"', 
            '"needs_reply": true',
            'personal'
        ])
    
    @staticmethod  
    def is_business_email(message) -> bool:
        """判断是否为商务邮件"""
        content = message.content if hasattr(message, 'content') else str(message)
        return any(keyword in content.lower() for keyword in [
            '"category": "business"',
            'business',
            'meeting',
            'proposal'
        ])
    
    @staticmethod
    def needs_reply(message) -> bool:
        """判断是否需要回复"""
        content = message.content if hasattr(message, 'content') else str(message)
        return '"needs_reply": true' in content.lower()
    
    @staticmethod
    def is_spam(message) -> bool:
        """判断是否为垃圾邮件"""
        content = message.content if hasattr(message, 'content') else str(message)
        return any(keyword in content.lower() for keyword in [
            '"category": "spam"',
            'spam',
            'suspicious'
        ])
    
    @staticmethod
    def user_confirmed(message) -> bool:
        """判断用户是否确认发送"""
        content = message.content if hasattr(message, 'content') else str(message)
        return any(keyword in content.lower() for keyword in [
            'confirm_send',
            'user confirmed',
            'approved'
        ])
    
    @staticmethod
    def user_wants_modification(message) -> bool:
        """判断用户是否要求修改"""
        content = message.content if hasattr(message, 'content') else str(message)
        return any(keyword in content.lower() for keyword in [
            'modify_reply',
            'needs modification',
            'change'
        ])


class AdvancedEmailGraphWorkflow:
    """高级邮件图工作流"""
    
    def __init__(self):
        self.conditions = EmailConditions()
        self.builder = DiGraphBuilder()
        self.current_email_context = {}
        self.setup_specialized_agents()
        self.build_advanced_graph()
    
    def setup_specialized_agents(self):
        """设置专门化的代理"""
        
        # 1. 智能分类器 - 更精确的分类
        self.smart_classifier = AssistantAgent(
            name="SmartClassifier",
            model_client=model_client,
            system_message="""你是高级邮件分类AI。分析邮件的多个维度进行精确分类。

分析维度:
1. 内容类型 (个人/商务/系统/营销)
2. 紧急程度 (高/中/低)  
3. 回复需求 (必须/建议/不需要)
4. 情感倾向 (正面/中性/负面)

返回JSON格式:
{
    "category": "Personal|Business|System|Marketing|Spam",
    "urgency": "High|Medium|Low", 
    "reply_needed": true|false,
    "sentiment": "Positive|Neutral|Negative",
    "confidence": 0.95,
    "keywords": ["关键词1", "关键词2"],
    "reason": "详细分类原因"
}"""
        )
        
        # 2. 个人邮件处理器
        self.personal_handler = AssistantAgent(
            name="PersonalHandler",
            model_client=model_client,
            system_message="""你专门处理个人邮件。生成温暖、友好的回复。

特点:
- 使用轻松友好的语调
- 包含个人化的问候
- 适当使用表情符号
- 体现关心和兴趣

输出JSON格式的回复建议。"""
        )
        
        # 3. 商务邮件处理器  
        self.business_handler = AssistantAgent(
            name="BusinessHandler",
            model_client=model_client,
            system_message="""你专门处理商务邮件。生成专业、正式的回复。

特点:
- 使用正式商务语调
- 结构清晰，逻辑性强
- 包含必要的商务礼仪
- 明确的行动项和时间线

输出JSON格式的专业回复。"""
        )
        
        # 4. 智能路由器 - 基于多条件的路由
        self.smart_router = AssistantAgent(
            name="SmartRouter", 
            model_client=model_client,
            system_message="""你是智能路由决策器。基于邮件分类结果做出最佳路由决策。

路由规则:
- Personal + reply_needed=true → ROUTE_TO_PERSONAL
- Business + reply_needed=true → ROUTE_TO_BUSINESS  
- Spam → ROUTE_TO_SPAM_FILTER
- System + reply_needed=false → ROUTE_TO_ARCHIVE
- 不确定情况 → ROUTE_TO_MANUAL

只输出路由指令。"""
        )
        
        # 5. 回复优化器
        self.reply_optimizer = AssistantAgent(
            name="ReplyOptimizer",
            model_client=model_client,
            system_message="""你是回复优化专家。改进和完善生成的邮件回复。

优化方面:
1. 语法和拼写检查
2. 语调一致性
3. 内容完整性  
4. 专业度提升
5. 个性化增强

输出优化后的回复内容。"""
        )
        
        # 6. 垃圾邮件过滤器
        self.spam_filter = AssistantAgent(
            name="SpamFilter",
            model_client=model_client,
            system_message="""你是垃圾邮件过滤器。识别和处理垃圾邮件。

处理方式:
1. 确认垃圾邮件特征
2. 记录发件人信息
3. 标记为垃圾邮件
4. 不进行回复

输出: SPAM_FILTERED"""
        )
        
        # 7. 用户交互代理
        self.user_interaction = AssistantAgent(
            name="UserInteraction",
            model_client=model_client,
            system_message="""你负责与用户的交互。获取用户的回复指令和确认。

任务:
1. 展示邮件分类结果
2. 请求用户提供回复指令
3. 展示生成的回复
4. 获取用户确认

根据用户响应输出相应的指令。"""
        )
        
        # 8. 发送执行器
        self.send_executor = AssistantAgent(
            name="SendExecutor", 
            model_client=model_client,
            system_message="""你是邮件发送执行器。负责最终的邮件发送。

任务:
1. 验证邮件格式
2. 调用发送函数
3. 处理发送结果
4. 记录发送日志

输出发送状态和结果。"""
        )
    
    def build_advanced_graph(self):
        """构建高级图结构"""
        
        # 添加所有节点
        nodes = [
            self.smart_classifier,
            self.smart_router, 
            self.personal_handler,
            self.business_handler,
            self.reply_optimizer,
            self.spam_filter,
            self.user_interaction,
            self.send_executor
        ]
        
        for node in nodes:
            self.builder.add_node(node)
        
        # 设置起始节点 <mcreference link="https://microsoft.github.io/autogen/stable//user-guide/agentchat-user-guide/graph-flow.html" index="1">1</mcreference>
        self.builder.set_start_node(self.smart_classifier)
        
        # 构建执行流程
        # 1. 分类器 -> 路由器
        self.builder.add_edge(self.smart_classifier, self.smart_router)
        
        # 2. 路由器的条件分支 <mcreference link="https://microsoft.github.io/autogen/stable//user-guide/agentchat-user-guide/graph-flow.html" index="1">1</mcreference>
        self.builder.add_conditional_edges(
            source=self.smart_router,
            condition_to_target={
                lambda msg: "ROUTE_TO_PERSONAL" in msg.content: self.personal_handler,
                lambda msg: "ROUTE_TO_BUSINESS" in msg.content: self.business_handler,
                lambda msg: "ROUTE_TO_SPAM_FILTER" in msg.content: self.spam_filter,
                lambda msg: "ROUTE_TO_MANUAL" in msg.content: self.user_interaction
            }
        )
        
        # 3. 处理器 -> 优化器
        self.builder.add_edge(self.personal_handler, self.reply_optimizer)
        self.builder.add_edge(self.business_handler, self.reply_optimizer)
        
        # 4. 优化器 -> 用户交互
        self.builder.add_edge(self.reply_optimizer, self.user_interaction)
        
        # 5. 用户交互的条件分支
        self.builder.add_conditional_edges(
            source=self.user_interaction,
            condition_to_target={
                lambda msg: "SEND_APPROVED" in msg.content: self.send_executor,
                lambda msg: "MODIFY_REQUESTED" in msg.content: self.reply_optimizer,  # 循环优化
                lambda msg: "CANCELLED" in msg.content: None  # 结束流程
            }
        )
        
        # 构建图
        self.graph = self.builder.build()
        
        # 创建GraphFlow
        self.flow = GraphFlow(
            participants=self.builder.get_participants(),
            graph=self.graph,
            termination_condition=MaxMessageTermination(20)  # 防止无限循环
        )
    
    async def process_email_advanced(self, sender: str, subject: str, content: str, user_instruction: str = None) -> Dict[str, Any]:
        """
        高级邮件处理
        
        Args:
            sender: 发件人
            subject: 邮件主题
            content: 邮件内容  
            user_instruction: 用户回复指令(可选)
            
        Returns:
            详细的处理结果
        """
        
        # 保存邮件上下文
        self.current_email_context = {
            "sender": sender,
            "subject": subject, 
            "content": content,
            "user_instruction": user_instruction
        }
        
        # 构建任务
        task = f"""
处理邮件任务:

发件人: {sender}
主题: {subject}
内容: {content}
用户指令: {user_instruction or "待获取"}

请按照高级图工作流进行完整处理。
"""
        
        print(f"🚀 启动高级邮件处理工作流")
        print(f"📧 邮件: {subject}")
        print(f"👤 发件人: {sender}")
        if user_instruction:
            print(f"💬 用户指令: {user_instruction}")
        print("=" * 60)
        
        try:
            # 执行图工作流 <mcreference link="https://microsoft.github.io/autogen/stable//user-guide/agentchat-user-guide/graph-flow.html" index="1">1</mcreference>
            result = await self.flow.run(task=task)
            
            print("\n✅ 高级工作流执行完成!")
            
            # 详细解析结果
            return self._parse_advanced_result(result)
            
        except Exception as e:
            print(f"❌ 高级工作流执行出错: {e}")
            import traceback
            traceback.print_exc()
            return {"status": "error", "error": str(e)}
    
    def _parse_advanced_result(self, result) -> Dict[str, Any]:
        """解析高级工作流结果"""
        
        messages = result.messages if hasattr(result, 'messages') else []
        
        # 提取各阶段信息
        classification_result = None
        routing_decision = None
        reply_content = None
        optimization_result = None
        final_status = None
        
        execution_path = []
        
        for msg in messages:
            content = msg.content if hasattr(msg, 'content') else str(msg)
            source = msg.source if hasattr(msg, 'source') else "Unknown"
            
            execution_path.append(f"{source}: {content[:100]}...")
            
            # 提取分类结果
            if source == "SmartClassifier" and '{' in content:
                try:
                    json_start = content.find('{')
                    json_end = content.rfind('}') + 1
                    classification_result = json.loads(content[json_start:json_end])
                except:
                    pass
            
            # 提取路由决策
            if source == "SmartRouter" and "ROUTE_TO_" in content:
                routing_decision = content.strip()
            
            # 提取回复内容
            if source in ["PersonalHandler", "BusinessHandler"] and '{' in content:
                try:
                    json_start = content.find('{')
                    json_end = content.rfind('}') + 1
                    reply_content = json.loads(content[json_start:json_end])
                except:
                    pass
            
            # 提取最终状态
            if any(status in content for status in ['SUCCESS', 'FAILED', 'SPAM_FILTERED', 'CANCELLED']):
                final_status = content.strip()
        
        return {
            "status": "completed",
            "classification": classification_result,
            "routing": routing_decision,
            "reply": reply_content, 
            "final_status": final_status,
            "execution_path": execution_path,
            "total_steps": len(messages),
            "email_context": self.current_email_context
        }


async def demo_advanced_workflow():
    """演示高级图工作流"""
    
    print("🎯 高级邮件图工作流演示")
    print("基于AutoGen DiGraphBuilder的完整解决方案")
    print("=" * 70)
    
    # 创建高级工作流
    workflow = AdvancedEmailGraphWorkflow()
    
    # 测试不同类型的邮件
    test_cases = [
        {
            "email": {
                "sender": "alice@friend.com",
                "subject": "Weekend Plans?",
                "content": "Hey! How about we go hiking this weekend? The weather looks perfect!"
            },
            "user_instruction": "告诉她我很想去，建议周六早上8点出发"
        },
        {
            "email": {
                "sender": "client@business.com", 
                "subject": "Project Proposal Review",
                "content": "Please review the attached proposal and provide feedback by Friday."
            },
            "user_instruction": "告诉他我会在周四前完成审查并提供详细反馈"
        },
        {
            "email": {
                "sender": "spam@suspicious.com",
                "subject": "Congratulations! You've won!",
                "content": "Click here immediately to claim your $10,000 prize! Limited time offer!"
            }
        }
    ]
    
    # 处理每个测试案例
    for i, case in enumerate(test_cases, 1):
        print(f"\n📧 测试案例 {i}:")
        print(f"主题: {case['email']['subject']}")
        
        result = await workflow.process_email_advanced(
            **case['email'],
            user_instruction=case.get('user_instruction')
        )
        
        print(f"\n📊 处理结果:")
        print(f"  状态: {result.get('status')}")
        print(f"  分类: {result.get('classification', {}).get('category', 'N/A')}")
        print(f"  路由: {result.get('routing', 'N/A')}")
        print(f"  最终状态: {result.get('final_status', 'N/A')}")
        print(f"  执行步骤: {result.get('total_steps', 0)}")
        
        print("\n🔄 执行路径:")
        for step in result.get('execution_path', [])[:5]:  # 只显示前5步
            print(f"    {step}")
        
        print("-" * 50)


if __name__ == "__main__":
    asyncio.run(demo_advanced_workflow())