# Rendering on the Windows PC (RTX 3060)

The cloud machine has 4 CPU cores; the PC's NVIDIA card makes decoding, encoding and transcription much faster.

One-time setup (PowerShell, in the folder that will hold the repo):

    git clone -b claude/youtube-pokemon-editing-9m0llb https://github.com/apples0zz/apples0zz.git
    cd apples0zz
    py -3.12 -m pip install -r editor/requirements.txt "opencv-python-headless<5" nvidia-cublas-cu12 nvidia-cudnn-cu12
    ffmpeg -hide_banner -encoders | findstr nvenc        # must list h264_nvenc

Every episode (add `--gpu`, or set RIP_GPU=1 once):

    $env:RIP_GPU = "1"
    py -3.12 editor/prep.py rip-ep01
    py -3.12 editor/build_rip.py rip-ep01
    py -3.12 editor/build_rip.py rip-ep01 --short

Results land in work/<project>/out/.
