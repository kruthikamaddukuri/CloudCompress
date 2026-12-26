const API_URL = "https://ugtlceadi2.execute-api.ap-south-1.amazonaws.com/upload-url";

const imageInput = document.getElementById("imageInput");
const uploadBtn = document.getElementById("uploadBtn");
const statusText = document.getElementById("status");

uploadBtn.addEventListener("click", async function () {
    const file = imageInput.files[0];

    if (!file) {
        statusText.textContent = "Please select an image first.";
        return;
    }

    if (!file.type.startsWith("image/")) {
        statusText.textContent = "Please select a valid image.";
        return;
    }

    try {
        uploadBtn.disabled = true;
        statusText.textContent = "Uploading image...";

        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                filename: file.name,
                content_type: file.type
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not generate upload URL");
        }

        const uploadResponse = await fetch(data.upload_url, {
            method: "PUT",
            headers: {
                "Content-Type": file.type
            },
            body: file
        });

        if (!uploadResponse.ok) {
            throw new Error("Image upload failed");
        }

        statusText.textContent = "Upload successful! Image is being compressed.";

    } catch (error) {
        statusText.textContent = "Error: " + error.message;
        console.error(error);
    } finally {
        uploadBtn.disabled = false;
    }
});