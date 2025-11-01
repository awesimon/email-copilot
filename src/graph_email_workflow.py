"""
基于AutoGen DiGraphBuilder的邮件处理工作流
使用图结构来定义清晰的邮件处理流程
"""
import asyncio
from typing import Dict, Any, List
import json

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import DiGraphBuilder, GraphFlow
from autogen_agentchat.conditions import MaxMessageTermination
from autogen_agentchat.ui import Console
from autogen_agentchat.messages import TextMessage

from llm.model_client import model_client
from tools.mail_tool import send_email


class EmailGraphWorkflow:
    """基于图的邮件工作流管理器"""
    
    def __init__(self):
        self.builder = DiGraphBuilder()
        self.setup_agents()
        self.build_graph()
        
    def setup_agents(self):
        """设置工作流中的各个代理节点"""
        
        # 1. 邮件分类器 - 入口节点
        self.classifier = AssistantAgent(
            name="EmailClassifier",
            model_client=model_client,
            system_message="""你是邮件分类专家。分析邮件内容并返回JSON格式的分类结果。

分类规则:
- Personal: 个人邮件，需要回复
- Business: 商务邮件，需要回复  
- Spam: 垃圾邮件，无需回复
- Newsletter: 新闻通讯，无需回复
- System: 系统通知，无需回复

返回格式:
{
    "category": "Personal|Business|Spam|Newsletter|System",
    "confidence": 0.95,
    "reason": "分类原因",
    "needs_reply": true|false
}

只返回JSON，不要其他内容。"""
        )
        
        # 2. 决策路由器 - 根据分类结果决定路径
        self.router = AssistantAgent(
            name="DecisionRouter", 
            model_client=model_client,
            system_message="""你是决策路由器。根据邮件分类结果决定下一步处理。

规则:
- 如果needs_reply=true，输出: ROUTE_TO_REPLY
- 如果needs_reply=false，输出: ROUTE_TO_ARCHIVE
- 如果分类不确定，输出: ROUTE_TO_MANUAL

只输出路由指令，不要其他内容。"""
        )
        
        # 3. 回复生成器 - 生成邮件回复
        self.reply_generator = AssistantAgent(
            name="ReplyGenerator",
            model_client=model_client, 
            system_message="""你是专业的邮件回复生成器。根据原邮件内容和用户指令生成合适的回复。

生成规则:
1. 保持专业和友好的语调
2. 回复要简洁明了
3. 包含必要的信息
4. 使用合适的邮件格式

返回格式:
{
    "subject": "回复主题",
    "content": "邮件正文",
    "tone": "professional|friendly|formal"
}

只返回JSON格式的回复内容。"""
        )
        
        # 4. 用户确认器 - 获取用户确认
        self.user_confirmer = AssistantAgent(
            name="UserConfirmer",
            model_client=model_client,
            system_message="""你是用户确认助手。展示生成的邮件回复并请求用户确认。

任务:
1. 清晰展示生成的邮件内容
2. 询问用户是否确认发送
3. 处理用户的修改请求

输出格式:
CONFIRM_SEND - 用户确认发送
MODIFY_REPLY - 用户要求修改  
CANCEL_SEND - 用户取消发送"""
        )
        
        # 5. 邮件发送器 - 实际发送邮件
        self.email_sender = AssistantAgent(
            name="EmailSender",
            model_client=model_client,
            system_message="""你是邮件发送执行器。负责调用邮件发送功能。

任务:
1. 解析邮件内容
2. 调用send_email函数
3. 报告发送结果

输出发送状态: SUCCESS 或 FAILED"""
        )
        
        # 6. 归档处理器 - 处理不需要回复的邮件
        self.archiver = AssistantAgent(
            name="EmailArchiver", 
            model_client=model_client,
            system_message="""你是邮件归档处理器。处理不需要回复的邮件。

任务:
1. 记录邮件信息
2. 标记为已处理
3. 输出处理结果

输出: ARCHIVED"""
        )
        
        # 7. 手动处理器 - 处理需要人工干预的邮件
        self.manual_handler = AssistantAgent(
            name="ManualHandler",
            model_client=model_client, 
            system_message="""你是手动处理助手。处理需要人工干预的复杂邮件。

任务:
1. 分析复杂情况
2. 提供处理建议
3. 等待用户决策

输出: MANUAL_REVIEW_NEEDED"""
        )
    
    def build_graph(self):
        """构建邮件处理的有向图"""
        
        # 添加所有节点
        self.builder.add_node(self.classifier)      # 入口节点
        self.builder.add_node(self.router)          # 决策节点
        self.builder.add_node(self.reply_generator) # 回复生成
        self.builder.add_node(self.user_confirmer)  # 用户确认
        self.builder.add_node(self.email_sender)    # 邮件发送
        self.builder.add_node(self.archiver)        # 归档处理
        self.builder.add_node(self.manual_handler)  # 手动处理
        
        # 构建执行流程
        # 1. 分类器 -> 路由器
        self.builder.add_edge(self.classifier, self.router)
        
        # 2. 路由器的条件分支 <mcreference link="https://microsoft.github.io/autogen/stable//user-guide/agentchat-user-guide/graph-flow.html" index="1">1</mcreference>
        self.builder.add_conditional_edges(
            source=self.router,
            condition_to_target={
                lambda msg: "ROUTE_TO_REPLY" in msg.content: self.reply_generator,
                lambda msg: "ROUTE_TO_ARCHIVE" in msg.content: self.archiver, 
                lambda msg: "ROUTE_TO_MANUAL" in msg.content: self.manual_handler
            }
        )
        
        # 3. 回复生成 -> 用户确认
        self.builder.add_edge(self.reply_generator, self.user_confirmer)
        
        # 4. 用户确认的条件分支
        self.builder.add_conditional_edges(
            source=self.user_confirmer,
            condition_to_target={
                lambda msg: "CONFIRM_SEND" in msg.content: self.email_sender,
                lambda msg: "MODIFY_REPLY" in msg.content: self.reply_generator,  # 循环回到生成器
                lambda msg: "CANCEL_SEND" in msg.content: self.archiver
            }
        )
        
        # 构建图
        self.graph = self.builder.build()
        
        # 创建GraphFlow <mcreference link="https://microsoft.github.io/autogen/stable//user-guide/agentchat-user-guide/graph-flow.html" index="1">1</mcreference># 创建GraphFlow，添加终止条件
        self.flow = GraphFlow(
            participants=self.builder.get_participants(),
            graph=self.graph,
            termination_condition=MaxMessageTermination(15)  # 最多15条消息防止无限循环
        )
    
    async def process_email(self, sender: str, subject: str, content: str) -> Dict[str, Any]:
        """
        处理邮件的主入口
        
        Args:
            sender: 发件人
            subject: 邮件主题  
            content: 邮件内容
            
        Returns:
            处理结果
        """
        
        # 构建任务描述
        task = f"""
处理以下邮件:

发件人: {sender}
主题: {subject}
内容: {content}

请按照图工作流进行处理。
"""
        
        print(f"🚀 开始处理邮件: {subject}")
        print(f"📧 发件人: {sender}")
        print("-" * 50)
        
        try:
            # 执行图工作流 <mcreference link="https://microsoft.github.io/autogen/stable//user-guide/agentchat-user-guide/graph-flow.html" index="1">1</mcreference>
            result = await self.flow.run(task=task)
            
            print("✅ 邮件处理完成!")
            
            # 解析结果
            return self._parse_workflow_result(result)
            
        except Exception as e:
            print(f"❌ 处理邮件时出错: {e}")
            return {"status": "error", "error": str(e)}
    
    def _parse_workflow_result(self, result) -> Dict[str, Any]:
        """解析工作流执行结果"""
        
        messages = result.messages if hasattr(result, 'messages') else []
        
        # 提取关键信息
        classification = None
        routing_decision = None
        final_action = None
        
        for msg in messages:
            content = msg.content if hasattr(msg, 'content') else str(msg)
            
            # 提取分类结果
            if 'category' in content and '{' in content:
                try:
                    json_start = content.find('{')
                    json_end = content.rfind('}') + 1
                    classification = json.loads(content[json_start:json_end])
                except:
                    pass
            
            # 提取路由决策
            if any(route in content for route in ['ROUTE_TO_REPLY', 'ROUTE_TO_ARCHIVE', 'ROUTE_TO_MANUAL']):
                routing_decision = content.strip()
            
            # 提取最终动作
            if any(action in content for action in ['SUCCESS', 'FAILED', 'ARCHIVED', 'MANUAL_REVIEW_NEEDED']):
                final_action = content.strip()
        
        return {
            "status": "completed",
            "classification": classification,
            "routing_decision": routing_decision, 
            "final_action": final_action,
            "total_messages": len(messages)
        }


async def demo_graph_workflow():
    """演示图工作流"""
    
    print("🎯 AutoGen DiGraphBuilder 邮件工作流演示")
    print("=" * 60)
    
    # 创建工作流
    workflow = EmailGraphWorkflow()
    
    # 测试邮件
    test_emails = [
        {
            "sender": "friend@example.com",
            "subject": "Coffee this weekend?", 
            "content": "Hey! Want to grab coffee this weekend? Let me know what works for you."
        },
        {
            "sender": "newsletter@company.com",
            "subject": "Weekly Newsletter #42",
            "content": "This week's top stories in tech..."
        },
        {
            "sender": "spam@suspicious.com", 
            "subject": "You've won $1,000,000!!!",
            "content": "Congratulations! Click here to claim your prize..."
        }
    ]
    
    # 处理每封邮件
    for i, email in enumerate(test_emails, 1):
        print(f"\n📧 测试邮件 {i}:")
        result = await workflow.process_email(**email)
        
        print(f"📊 处理结果:")
        for key, value in result.items():
            print(f"  {key}: {value}")
        
        print("-" * 40)


if __name__ == "__main__":
    asyncio.run(demo_graph_workflow())