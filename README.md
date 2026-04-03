# PaddleOCR Docker

基于 [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) 的 GPU 推理镜像，采用多阶段构建，镜像精简，开箱即用。

## 环境

| 组件 | 版本 |
|------|------|
| 基础镜像 | `nvidia/cuda:13.1.0-runtime-ubuntu22.04` |
| Python | 3.10（conda 虚拟环境） |
| PaddlePaddle GPU | 3.2.0（cu126） |
| PaddleOCR | latest（`paddleocr[all]`） |

## 前置要求

- Docker（已安装 [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)）
- 支持 CUDA 12.6 的 NVIDIA GPU

## 构建镜像

```bash
docker build -t ppocr .
```

> 构建采用多阶段 build，builder 阶段安装 conda 和所有依赖，最终镜像只保留 conda 虚拟环境，不含 conda 本体，体积更小。

## 使用

### 进入容器交互式 Shell

```bash
docker run -it --rm \
    --gpus '"device=0"' \
    -v ./test:/test \
    ppocr /bin/bash
```

> `--gpus '"device=0"'` 指定使用第几块 GPU（改为实际的设备编号）。  
> `-v ./test:/test` 将本地 `test` 目录挂载到容器内的 `/test`，用于传入待识别文件和接收输出结果。

### 运行 OCR 识别

进入容器后，执行以下命令：

```bash
paddleocr ocr -i /test/your_file.pdf \
    --use_doc_orientation_classify False \
    --use_doc_unwarping False \
    --use_textline_orientation False \
    --save_path /test/output \
    --device gpu:0
```

#### 参数说明

| 参数 | 默认 | 说明 |
|------|------|------|
| `-i` | — | 输入文件路径（支持 PDF、图片） |
| `--use_doc_orientation_classify` | True | 是否自动检测并矫正文档方向，PDF 可关闭 |
| `--use_doc_unwarping` | True | 是否对弯曲/拍照文档做展平矫正，PDF 可关闭 |
| `--use_textline_orientation` | True | 是否检测文本行方向，PDF 可关闭 |
| `--save_path` | — | 识别结果保存目录 |
| `--device` | cpu | 推理设备，`gpu:0` 表示第 0 块 GPU |

> 对于排版规整的 PDF，建议关闭以上三个预处理模块以提升速度。

## 文件说明

```
.
├── Dockerfile          # 多阶段构建镜像定义
├── ubuntu.sources      # 清华 apt 镜像源配置（加速国内构建）
└── README.md
```
