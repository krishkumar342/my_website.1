# download_models.ps1 - downloads the YuNet and SFace models into the models folder
New-Item -ItemType Directory -Force -Path models | Out-Null
$base = "https://github.com/opencv/opencv_zoo/raw/main/models"
Invoke-WebRequest -Uri "$base/face_detection_yunet/face_detection_yunet_2023mar.onnx" -OutFile "models\face_detection_yunet_2023mar.onnx"
Invoke-WebRequest -Uri "$base/face_recognition_sface/face_recognition_sface_2021dec.onnx" -OutFile "models\face_recognition_sface_2021dec.onnx"
Write-Host "Models downloaded."
