# RTSP 录制与预览

这个项目使用 Python + OpenCV 从 RTSP 拉流，打开窗口实时预览，并在按下 `Esc` 后将已录制内容保存为 MP4 文件。

## 安装

```powershell
python -m pip install -r requirements.txt
```

## 运行

```powershell
python main.py "rtsp://user:password@host:554/stream"
```

可选参数：

- `--output`：指定输出 MP4 文件路径
- `--fps`：手动覆盖录制帧率
- `--window-title`：自定义预览窗口标题

示例：

```powershell
python main.py "rtsp://user:password@host:554/stream" --output ".\recordings\camera01.mp4"
```

## 行为说明

- 程序启动后会创建预览窗口并同步录制视频流。
- 按 `Esc` 或直接关闭窗口后，程序会释放资源并完成 MP4 文件保存。
- 如果 RTSP 流无法打开或首帧读取失败，程序会直接报错退出。
