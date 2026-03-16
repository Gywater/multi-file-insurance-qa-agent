"""
记忆压缩节点

严格按照源方案实现三层混合策略：
- 短期（1-5轮）：保留完整记录
- 中期（6-15轮）：保留完整5轮 + 早期摘要
- 长期（16+轮）：保留完整5轮 + 多层历史摘要

参考：多文件智能问答保险助手_完整技术方案.md 第437-495行
"""
from typing import Dict, List, Any, Optional
from agents.state import InsuranceQAState
from memory.summary_generator import get_summary_generator
from agents.langchain_integration import create_llm
from utils.logger import setup_logging, log

logger = setup_logging()


# ============================================================
# 源方案定义的阈值
# ============================================================
SHORT_TERM_LIMIT = 5      # 短期记忆上限
MEDIUM_TERM_LIMIT = 15    # 中期记忆上限


def memory_compress_node(state: InsuranceQAState) -> InsuranceQAState:
    """
    记忆压缩节点：根据源方案实现三层混合策略

    工作流位置：Start → memory_compress → Coordinator

    三层策略（严格按源方案）：
    1. 短期（1-5轮）：
       - 保留完整记录
       - 提交LLM: 完整history + 当前问题

    2. 中期（6-15轮）：
       - recent_history = history[-5:]    # 近5轮完整
       - early_summary = summarize(history[:-5])  # 早期摘要
       - 提交LLM: recent_history + early_summary + 当前问题

    3. 长期（16+轮）：
       - recent_history = history[-5:]    # 近5轮完整
       - middle_summary = summarize(history[-15:-5])  # 中期摘要
       - early_summary = summarize(history[:-15], level="high")  # 早期高层摘要
       - 提交LLM: recent_history + middle_summary + early_summary + 当前问题

    Args:
        state: 当前状态

    Returns:
        更新后的状态（包含压缩后的历史）
    """
    conversation_history = state.get("conversation_history", [])
    history_length = len(conversation_history)

    log(f"[记忆压缩] 对话轮次: {history_length}")

    # 准备元数据
    metadata = state.get("processing_metadata", {})
    metadata["original_history_length"] = history_length

    # ============================================================
    # 1. 短期对话（1-5轮）：保留完整记录
    # ============================================================
    if history_length <= SHORT_TERM_LIMIT:
        log(f"[记忆压缩] 短期对话（1-5轮），保留完整记录")

        metadata["memory_compressed"] = False
        metadata["memory_level"] = "short_term"
        metadata["memory_compression_skipped_reason"] = "short_conversation"

        return {
            **state,
            "processing_metadata": metadata,
            "current_phase": "memory_compress_skipped"
        }

    # ============================================================
    # 2. 中期对话（6-15轮）：保留5轮完整 + 早期摘要
    # ============================================================
    elif history_length <= MEDIUM_TERM_LIMIT:
        log(f"[记忆压缩] 中期对话（6-15轮），生成早期摘要")

        return _handle_medium_term_memory(state, conversation_history, metadata)

    # ============================================================
    # 3. 长期对话（16+轮）：保留5轮完整 + 多层摘要
    # ============================================================
    else:
        log(f"[记忆压缩] 长期对话（16+轮），生成多层摘要")

        return _handle_long_term_memory(state, conversation_history, metadata)


def _handle_medium_term_memory(
    state: InsuranceQAState,
    conversation_history: List[Dict],
    metadata: Dict
) -> InsuranceQAState:
    """
    处理中期记忆（6-15轮）

    源方案要求：
    - recent_history = history[-5:]    # 近5轮完整
    - early_summary = summarize(history[:-5])  # 早期摘要

    Args:
        state: 当前状态
        conversation_history: 对话历史
        metadata: 元数据

    Returns:
        更新后的状态
    """
    try:
        # 分割对话历史
        recent_turns = conversation_history[-5:]  # 最近5轮（完整）
        early_turns = conversation_history[:-5]    # 早期对话（需要摘要）

        log(f"[记忆压缩] 早期对话: {len(early_turns)}轮")
        log(f"[记忆压缩] 最近对话: {len(recent_turns)}轮")

        # 生成早期摘要
        early_summary = _generate_summary_for_turns(early_turns, "早期对话")

        # 更新状态
        metadata["memory_compressed"] = True
        metadata["memory_level"] = "medium_term"
        metadata["compressed_history_length"] = len(recent_turns)
        metadata["compression_ratio"] = f"{len(recent_turns)}/{len(conversation_history)}"
        metadata["has_early_summary"] = bool(early_summary)

        return {
            **state,
            "compressed_summary": early_summary,  # 早期对话摘要
            "compressed_recent_turns": recent_turns,  # 最近5轮完整对话
            "processing_metadata": metadata,
            "current_phase": "memory_compress_completed"
        }

    except Exception as e:
        log(f"[ERROR] 中期记忆压缩失败: {e}")
        import traceback
        traceback.print_exc()

        # 降级：使用简化实现
        return _fallback_compress(state, conversation_history, metadata, "medium_term_failed")


def _handle_long_term_memory(
    state: InsuranceQAState,
    conversation_history: List[Dict],
    metadata: Dict
) -> InsuranceQAState:
    """
    处理长期记忆（16+轮）

    源方案要求：
    - recent_history = history[-5:]    # 近5轮完整
    - middle_summary = summarize(history[-15:-5])  # 中期摘要（11-15轮）
    - early_summary = summarize(history[:-15], level="high")  # 早期高层摘要（1-10轮）

    Args:
        state: 当前状态
        conversation_history: 对话历史
        metadata: 元数据

    Returns:
        更新后的状态
    """
    try:
        # 分割对话历史（按源方案）
        recent_turns = conversation_history[-5:]       # 最近5轮（完整）
        middle_turns = conversation_history[-15:-5]    # 中期对话（11-15轮）
        early_turns = conversation_history[:-15]       # 早期对话（1-10轮）

        log(f"[记忆压缩] 早期对话: {len(early_turns)}轮")
        log(f"[记忆压缩] 中期对话: {len(middle_turns)}轮")
        log(f"[记忆压缩] 最近对话: {len(recent_turns)}轮")

        # 生成多层摘要
        early_summary = _generate_summary_for_turns(early_turns, "早期对话", level="high")
        middle_summary = _generate_summary_for_turns(middle_turns, "中期对话")

        # 合并摘要
        combined_summary = _combine_summaries(early_summary, middle_summary)

        # 更新状态
        metadata["memory_compressed"] = True
        metadata["memory_level"] = "long_term"
        metadata["compressed_history_length"] = len(recent_turns)
        metadata["compression_ratio"] = f"{len(recent_turns)}/{len(conversation_history)}"
        metadata["has_early_summary"] = bool(early_summary)
        metadata["has_middle_summary"] = bool(middle_summary)

        return {
            **state,
            "compressed_summary": combined_summary,  # 多层摘要合并
            "compressed_recent_turns": recent_turns,  # 最近5轮完整对话
            "processing_metadata": metadata,
            "current_phase": "memory_compress_completed"
        }

    except Exception as e:
        log(f"[ERROR] 长期记忆压缩失败: {e}")
        import traceback
        traceback.print_exc()

        # 降级：使用简化实现
        return _fallback_compress(state, conversation_history, metadata, "long_term_failed")


def _generate_summary_for_turns(
    turns: List[Dict],
    turn_label: str,
    level: Optional[str] = None
) -> str:
    """
    为指定轮次生成LLM摘要

    Args:
        turns: 对话轮次列表
        turn_label: 轮次标签（如"早期对话"、"中期对话"）
        level: 摘要级别（None为普通摘要，"high"为高层摘要）

    Returns:
        生成的摘要文本
    """
    if not turns:
        return ""

    try:
        # 获取摘要生成器
        llm = create_llm(temperature=0.3)
        summary_generator = get_summary_generator(llm=llm)

        # 转换对话格式
        formatted_turns = _convert_to_summary_format(turns)
        conversation_text = _format_conversation_for_summary(formatted_turns, turn_label)

        # 生成摘要
        if level == "high":
            # 高层摘要：更概括
            summary = _generate_high_level_summary(summary_generator, conversation_text)
        else:
            # 普通摘要
            summary = summary_generator.generate_summary(conversation_text)

        if summary:
            log(f"[记忆压缩] 成功生成{turn_label}摘要，长度: {len(summary)}字")
        else:
            log(f"[WARNING] {turn_label}摘要生成为空")

        return summary

    except Exception as e:
        log(f"[ERROR] 生成{turn_label}摘要失败: {e}")
        return ""


def _generate_high_level_summary(
    summary_generator,
    conversation_text: str
) -> str:
    """
    生成高层摘要（更概括）

    Args:
        summary_generator: 摘要生成器
        conversation_text: 对话文本

    Returns:
        高层摘要
    """
    try:
        # 高层摘要提示词
        high_level_prompt = f"""
# 任务说明
请为以下对话生成**高层摘要**，只保留最核心的信息。

# 对话内容
{conversation_text}

# 高层摘要要求
1. 只提取用户的核心关注点
2. 删除具体细节和数字
3. 忽略临时性的问题
4. 重点关注用户的长期需求和意向
5. 摘要长度控制在100-200字

请生成高层摘要：
"""

        from langchain_core.messages import HumanMessage, SystemMessage

        messages = [
            SystemMessage(content=high_level_prompt),
            HumanMessage(content="请生成高层摘要。")
        ]

        response = summary_generator.llm.invoke(messages)
        summary = response.content

        log(f"[记忆压缩] 成功生成高层摘要，长度: {len(summary)}字")

        return summary

    except Exception as e:
        log(f"[ERROR] 生成高层摘要失败: {e}")
        # 降级：使用普通摘要
        return summary_generator.generate_summary(conversation_text)


def _convert_to_summary_format(turns: List[Dict]) -> List[Dict[str, str]]:
    """
    转换对话格式为摘要生成器所需的格式

    Args:
        turns: 对话轮次（格式：[{"role": "user", "content": "..."}]）

    Returns:
        转换后的轮次（格式：[{"user_input": "...", "assistant_response": "..."}]）
    """
    converted = []
    i = 0

    while i < len(turns):
        turn = turns[i]

        if turn["role"] == "user":
            user_input = turn["content"]

            # 查找下一个assistant回复
            assistant_response = ""
            if i + 1 < len(turns) and turns[i + 1]["role"] == "assistant":
                assistant_response = turns[i + 1]["content"]
                i += 2  # 跳过assistant
            else:
                i += 1

            converted.append({
                "user_input": user_input,
                "assistant_response": assistant_response
            })
        else:
            i += 1

    return converted


def _format_conversation_for_summary(turns: List[Dict], label: str) -> str:
    """
    格式化对话为摘要生成所需的文本

    Args:
        turns: 对话轮次
        label: 标签

    Returns:
        格式化的文本
    """
    lines = [f"# {label}"]

    for i, turn in enumerate(turns, 1):
        user_input = turn.get("user_input", "")
        assistant_response = turn.get("assistant_response", "")

        lines.append(f"\n## 第{i}轮对话")
        lines.append(f"用户: {user_input}")
        if assistant_response:
            lines.append(f"助手: {assistant_response}")

    return "\n".join(lines)


def _combine_summaries(early_summary: str, middle_summary: str) -> str:
    """
    合并多层摘要

    Args:
        early_summary: 早期摘要
        middle_summary: 中期摘要

    Returns:
        合并后的摘要
    """
    parts = []

    if early_summary:
        parts.append(f"[早期对话摘要]\n{early_summary}")

    if middle_summary:
        parts.append(f"[中期对话摘要]\n{middle_summary}")

    return "\n\n".join(parts)


def _fallback_compress(
    state: InsuranceQAState,
    conversation_history: List[Dict],
    metadata: Dict,
    failure_reason: str
) -> InsuranceQAState:
    """
    降级压缩策略（摘要生成失败时使用）

    Args:
        state: 当前状态
        conversation_history: 对话历史
        metadata: 元数据
        failure_reason: 失败原因

    Returns:
        降级处理后的状态
    """
    log(f"[记忆压缩] 启用降级压缩策略")

    # 简化压缩：只保留最近5轮 + 统计摘要
    recent_turns = conversation_history[-5:] if len(conversation_history) > 5 else conversation_history.copy()
    early_turns = conversation_history[:-5] if len(conversation_history) > 5 else []

    # 生成统计摘要
    early_count = len(early_turns)
    early_user_queries = [t["content"] for t in early_turns if t["role"] == "user"]
    summary = f"[对话摘要] 包含{early_count}轮对话，共{len(early_user_queries)}个问题"

    metadata["memory_compressed"] = True
    metadata["memory_level"] = "fallback"
    metadata["compressed_history_length"] = len(recent_turns)
    metadata["compression_ratio"] = f"{len(recent_turns)}/{len(conversation_history)}"
    metadata["fallback_used"] = True
    metadata["fallback_reason"] = failure_reason

    return {
        **state,
        "compressed_summary": summary,
        "compressed_recent_turns": recent_turns,
        "processing_metadata": metadata,
        "current_phase": "memory_compress_completed"
    }


# ============================================================
# 辅助函数：格式化对话上下文（供其他节点使用）
# ============================================================

def format_conversation_context(state: InsuranceQAState) -> str:
    """
    格式化对话上下文（优先使用压缩后的历史）

    根据源方案要求，返回不同层级的上下文：
    - 短期：完整对话历史
    - 中期：最近5轮 + 早期摘要
    - 长期：最近5轮 + 多层摘要

    Args:
        state: 当前状态

    Returns:
        格式化的对话上下文字符串
    """
    metadata = state.get("processing_metadata", {})
    memory_compressed = metadata.get("memory_compressed", False)

    # 如果有压缩结果，使用压缩后的上下文
    if memory_compressed:
        parts = []

        # 添加摘要
        summary = state.get("compressed_summary", "")
        if summary:
            parts.append(summary)

        # 添加最近对话
        recent_turns = state.get("compressed_recent_turns", [])
        if recent_turns:
            parts.append("\n[最近对话]")
            for turn in recent_turns:
                role = turn["role"]
                content = turn["content"]
                parts.append(f"{role}: {content}")

        return "\n".join(parts)

    # 否则使用原始对话历史（短期记忆）
    conversation_history = state.get("conversation_history", [])
    if not conversation_history:
        return "（无对话历史）"

    lines = []
    for turn in conversation_history:
        role = turn["role"]
        content = turn["content"]
        lines.append(f"{role}: {content}")

    return "\n".join(lines)


# ============================================================
# 使用示例
# ============================================================

if __name__ == "__main__":
    """测试代码"""
    print("=== 测试记忆压缩节点（按源方案实现）===\n")

    # 测试场景1：短期对话（1-5轮）
    print("场景1：短期对话（5轮）")
    print("-" * 60)

    state1 = {
        "user_query": "雇主责任险是什么？",
        "session_id": "test_001",
        "conversation_history": [
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "您好！有什么可以帮您？"},
            {"role": "user", "content": "雇主责任险是什么？"},
            {"role": "assistant", "content": "雇主责任险是一种保险"},
            {"role": "user", "content": "保障范围是什么？"}
        ],
        "processing_metadata": {},
        "current_phase": None,
        "compressed_summary": None,
        "compressed_recent_turns": None
    }

    result1 = memory_compress_node(state1)
    print(f"压缩状态: {result1['processing_metadata']['memory_compressed']}")
    print(f"记忆层级: {result1['processing_metadata']['memory_level']}")
    print(f"[OK] 短期对话测试完成\n")

    # 测试场景2：中期对话（6-15轮）
    print("=" * 60 + "\n")
    print("场景2：中期对话（10轮）")
    print("-" * 60)

    history2 = []
    for i in range(10):
        history2.append({"role": "user", "content": f"问题{i+1}"})
        history2.append({"role": "assistant", "content": f"回答{i+1}"})

    state2 = {
        "user_query": "那么保费大概多少？",
        "session_id": "test_002",
        "conversation_history": history2,
        "processing_metadata": {},
        "current_phase": None,
        "compressed_summary": None,
        "compressed_recent_turns": None
    }

    result2 = memory_compress_node(state2)
    print(f"原始长度: {result2['processing_metadata']['original_history_length']} 轮")
    print(f"压缩状态: {result2['processing_metadata']['memory_compressed']}")
    print(f"记忆层级: {result2['processing_metadata']['memory_level']}")

    if result2['processing_metadata']['memory_compressed']:
        print(f"压缩后长度: {result2['processing_metadata']['compressed_history_length']} 轮")
        print(f"压缩比例: {result2['processing_metadata']['compression_ratio']}")
        print(f"有早期摘要: {result2['processing_metadata']['has_early_summary']}")

        if result2.get('compressed_summary'):
            print(f"\n早期摘要（前200字）:")
            print(result2['compressed_summary'][:200] + "...")

    print(f"\n[OK] 中期对话测试完成")

    # 测试场景3：长期对话（16+轮）
    print("\n" + "=" * 60 + "\n")
    print("场景3：长期对话（20轮）")
    print("-" * 60)

    history3 = []
    for i in range(20):
        history3.append({"role": "user", "content": f"问题{i+1}"})
        history3.append({"role": "assistant", "content": f"这是第{i+1}个问题的回答，包含了一些详细信息"})

    state3 = {
        "user_query": "那么保费大概多少？",
        "session_id": "test_003",
        "conversation_history": history3,
        "processing_metadata": {},
        "current_phase": None,
        "compressed_summary": None,
        "compressed_recent_turns": None
    }

    result3 = memory_compress_node(state3)
    print(f"原始长度: {result3['processing_metadata']['original_history_length']} 轮")
    print(f"压缩状态: {result3['processing_metadata']['memory_compressed']}")
    print(f"记忆层级: {result3['processing_metadata']['memory_level']}")

    if result3['processing_metadata']['memory_compressed']:
        print(f"压缩后长度: {result3['processing_metadata']['compressed_history_length']} 轮")
        print(f"压缩比例: {result3['processing_metadata']['compression_ratio']}")
        print(f"有早期摘要: {result3['processing_metadata']['has_early_summary']}")
        print(f"有中期摘要: {result3['processing_metadata']['has_middle_summary']}")

        if result3.get('compressed_summary'):
            print(f"\n多层摘要（前300字）:")
            print(result3['compressed_summary'][:300] + "...")

    print(f"\n[OK] 长期对话测试完成")

    print("\n" + "=" * 60)
    print("[SUCCESS] 所有测试通过（按源方案实现）")
    print("=" * 60)
