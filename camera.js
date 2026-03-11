let stream;

async function startCamera() {

    try {

        stream = await navigator.mediaDevices.getUserMedia({
            video: {
                facingMode: "environment",
                width: { ideal: 1280 },
                height: { ideal: 720 }
            },
            audio: false
        });

        document.getElementById("video").srcObject = stream;

    } catch (err) {

        alert("Camera permission denied or not supported.");
        console.error(err);
    }
}

function stopCamera() {

    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }
}

function capturePhoto() {

    const video = document.getElementById("video");
    const canvas = document.getElementById("canvas");

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    canvas.getContext("2d").drawImage(video, 0, 0);

    // Restart stream for next capture
    stopCamera();
    startCamera();
}

window.onload = startCamera;