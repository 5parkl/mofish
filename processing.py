import docx
import random
import re
import os

def process_text(text):
    # 使用正则表达式匹配中文字符、英文单词、数字（包括小数）、标点符号以及其他字符
    tokens = re.findall(r'\d+\.\d+|\d+|[a-zA-Z]+|[\u4e00-\u9fff]|——|……|[，。、；：？！""''（）《》〈〉【】]+|\s+|[^\s]', text)

    segments = []
    current_segment = []
    current_length = 0

    for i, token in enumerate(tokens):
        # 如果当前 token 是空格，且前后是英文单词，则保留空格
        if token.isspace():
            if (i > 0 and re.match(r'^[a-zA-Z]+$', tokens[i - 1])) and (
                    i < len(tokens) - 1 and re.match(r'^[a-zA-Z]+$', tokens[i + 1])):
                current_segment.append(token)
            continue

        # 计算当前 token 的长度
        if re.match(r'^[a-zA-Z]+$', token):  # 英文单词算 3 个字符
            token_length = 3
        elif re.match(r'^[\u4e00-\u9fff]$', token):  # 中文字符算 1 个字符
            token_length = 1
        elif token.replace('.', '').isdigit():  # 数字算 1 个字符
            token_length = 1
        else:  # 标点符号和其他字符不计入长度
            token_length = 0

        # 如果当前段的长度加上当前 token 的长度超过随机长度，则将其作为一个段
        if current_length + token_length > random.randint(8, 16):
            segments.append(''.join(current_segment))
            current_segment = [token]
            current_length = token_length
        else:
            current_segment.append(token)
            current_length += token_length

    # 添加剩余的字符作为最后一个段
    if current_segment:
        segments.append(''.join(current_segment))

    # 处理段首的标点符号，并移除空白段落
    non_empty_segments = []
    for i in range(len(segments)):
        if segments[i].strip():  # 检查段落是否为空白
            if i > 0 and segments[i][0] in '。，”.,)）、》！？：:；;':
                # 只在上一段末尾没有相同标点时才追加
                if non_empty_segments and non_empty_segments[-1][-1] != segments[i][0]:
                    non_empty_segments[-1] += segments[i][0]
                segments[i] = segments[i][1:]

            # 如果处理后段落仍不为空，则添加到非空段落列表
            if segments[i].strip():
                non_empty_segments.append(segments[i])

    return non_empty_segments

# process_large_file 和 main 函数保持不变
def process_large_file(input_path,folder_path,base_name):
    output_path = os.path.join(folder_path, f"{base_name}_processed.txt")
    _,file_extension = os.path.splitext(input_path)
    if file_extension.lower() == '.txt':
        with open(input_path, 'r', encoding='utf-8') as input_file:
            buffer = []  # 缓存处理后的内容
            for line in input_file:
                segments = process_text(line)
                buffer.extend(segments)
                # 每处理 1000 行写入一次文件
                if len(buffer) >= 1000:
                    with open(output_path, 'a', encoding='utf-8') as output_file:
                        for segment in buffer:
                            output_file.write(segment + '\n')
                    buffer = []  # 清空缓存
            # 写入剩余内容
            if buffer:
                with open(output_path, 'a', encoding='utf-8') as output_file:
                    for segment in buffer:
                        output_file.write(segment + '\n')

    # 处理 .docx 文件
    elif file_extension.lower() == '.docx':
        doc = docx.Document(input_path)
        buffer = []  # 缓存处理后的内容
        for para in doc.paragraphs:
            segments = process_text(para.text)
            buffer.extend(segments)
            # 每处理 100 段写入一次文件
            if len(buffer) >= 100:
                with open(output_path, 'a', encoding='utf-8') as output_file:
                    for segment in buffer:
                        output_file.write(segment + '\n')
                buffer = []  # 清空缓存
        # 写入剩余内容
        if buffer:
            with open(output_path, 'a', encoding='utf-8') as output_file:
                for segment in buffer:
                    output_file.write(segment + '\n')
    else:
        print("不支持的文件格式")


