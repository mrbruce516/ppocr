# ── Stage 1: builder（安装 conda 和所有 Python 包）────────────────────────────
FROM nvidia/cuda:13.1.0-runtime-ubuntu22.04 AS builder

COPY ubuntu.sources /etc/apt/sources.list.d/ubuntu.sources
RUN chmod 1777 /tmp && \
    apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh && \
    bash Miniconda3-latest-Linux-x86_64.sh -b -p /opt/conda && \
    rm Miniconda3-latest-Linux-x86_64.sh && \
    rm -rf /var/lib/apt/lists/*

ENV PATH="/opt/conda/bin:$PATH"
RUN conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main && \
    conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r && \
    conda create -y -n paddleocr python=3.10 && \
    /opt/conda/envs/paddleocr/bin/pip config set global.index-url https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple && \
    /opt/conda/envs/paddleocr/bin/pip install --no-cache-dir paddlepaddle-gpu==3.2.0 \
    -i https://www.paddlepaddle.org.cn/packages/stable/cu126/ && \
    /opt/conda/envs/paddleocr/bin/pip install --no-cache-dir "paddleocr[all]" && \
    /opt/conda/envs/paddleocr/bin/pip cache purge

# ── Stage 2: runtime（只保留运行时必要内容）────────────────────────────────────
FROM nvidia/cuda:13.1.0-runtime-ubuntu22.04

COPY ubuntu.sources /etc/apt/sources.list.d/ubuntu.sources
RUN chmod 1777 /tmp && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    ccache \
    libgomp1 && \
    rm -rf /var/lib/apt/lists/*

# 只拷贝 paddleocr conda 环境，不带 conda 本体
COPY --from=builder /opt/conda/envs/paddleocr /opt/conda/envs/paddleocr

ENV PATH="/opt/conda/envs/paddleocr/bin:$PATH"

# 安装服务化
RUN paddlex --install serving

CMD ["paddlex", "--serve", "--pipeline", "/root/OCR.yaml"]