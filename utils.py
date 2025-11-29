# ========== 新增：清洗Windows非法字符 ==========
def clean_filename(filename):
    """
    过滤Windows文件名/目录名中的非法字符
    :param filename: 原始名称（如含?/:的章节名）
    :return: 清洗后的合法名称
    """
    # Windows非法字符列表
    illegal_chars = ['\\', '/', ':', '*', '?', '"', '<', '>', '|']
    # 替换所有非法字符为下划线（也可替换为空）
    for char in illegal_chars:
        filename = filename.replace(char, '_')
    # 额外处理：去除首尾空格/换行，避免路径异常
    filename = filename.strip()
    return filename