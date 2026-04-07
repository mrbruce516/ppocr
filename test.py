import base64
import requests
import os
import ast
def process_ocr_to_markdown():
    API_URL = "http://localhost:8080/ocr"
    file_path = "./1.pdf"
    output_md_path = "./ocr_result.md"

    # 1. 读取并编码文件
    try:
        with open(file_path, "rb") as file:
            file_bytes = file.read()
            file_data = base64.b64encode(file_bytes).decode("ascii")
    except FileNotFoundError:
        print(f"喂！找不到文件 {file_path} 啦，你确定路径对了吗？")
        return

    payload = {"file": file_data, "fileType": 0}

    # 2. 发起请求
    print("正在呼叫 OCR 接口，稍微等我一下哦...")
    response = requests.post(API_URL, json=payload)
    
    # 状态码检查
    if response.status_code != 200:
        print(f"API 请求失败了！状态码: {response.status_code}")
        return

    # 3. 解析结果并组装 Markdown
    result = response.json().get("result", {})
    ocr_results = result.get("ocrResults", [])
    
    if not ocr_results:
        print("哼，接口没有返回任何解析结果 (ocrResults为空)。")
        return

    md_content = f"# 文件 `{os.path.basename(file_path)}` 的 OCR 解析报告\n\n"

    for i, res in enumerate(ocr_results):
        # 提取并解析纯文本
        raw_result = res.get("prunedResult", "")
        extracted_texts = []
        
        # 智能解析：应对返回值为字典或被格式化为字符串的字典
        if isinstance(raw_result, dict):
            extracted_texts = raw_result.get("rec_texts", [])
        elif isinstance(raw_result, str):
            try:
                # 安全地将字符串求值为字典
                parsed_dict = ast.literal_eval(raw_result)
                if isinstance(parsed_dict, dict):
                    extracted_texts = parsed_dict.get("rec_texts", [])
                else:
                    extracted_texts = [raw_result]
            except (ValueError, SyntaxError):
                # 解析失败说明就是普通文本，原样保留
                extracted_texts = [raw_result]
                
        # 少女的优化：把双换行 "\n\n" 改成普通的单换行符 "\n" 
        # 如果你希望原本在同一行的文字尽量连在一起，也可以尝试用空格 " " 去 join 哦！
        text_result = "\n".join(str(t).strip() for t in extracted_texts if str(t).strip()) if extracted_texts else "*(未识别到文本)*"
        
        # 将当前结果写入 Markdown 结构
        md_content += f"## 第 {i + 1} 部分解析\n\n"
        md_content += f"{text_result}\n\n"
        md_content += "---\n\n"

    # 4. 写入 Markdown 文件
    with open(output_md_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"大功告成！Markdown 报告已经生成在这里啦: {output_md_path} ✨")

if __name__ == "__main__":
    process_ocr_to_markdown()