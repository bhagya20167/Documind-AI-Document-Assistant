
async function sendMessage() {

    const input = document.getElementById("message");
    const chatBox = document.getElementById("chat-box");
    const documentSelect = document.getElementById("document-select");

    const message = input.value.trim();
    const documentId = documentSelect.value;

    if (!message) {
        return;
    }

    // Display user message safely
    const userMessage = document.createElement("div");
    userMessage.className = "message user";
    userMessage.textContent = message;
    chatBox.appendChild(userMessage);

    input.value = "";

    try {

        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                document_id: documentId || null
            })
        });

        const data = await response.json();

        const botMessage = document.createElement("div");
        botMessage.className = "message bot";
        botMessage.textContent =
            data.answer || data.error || "No response";

        chatBox.appendChild(botMessage);

    } catch (error) {
        console.error("chat error:",error);
        const errorMessage = document.createElement("div");
        errorMessage.className = "message bot";
        errorMessage.textContent = "Error: "+ error.message;

        chatBox.appendChild(errorMessage);
    }

    chatBox.scrollTop = chatBox.scrollHeight;
}

async function uploadPDF() {

    const fileInput = document.getElementById("pdf-file");
    const status = document.getElementById("upload-status");

    const file = fileInput.files[0];

    if (!file) {
        status.textContent = "Please select a PDF.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    status.textContent = "Uploading...";

    try {

        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (response.ok) {

            status.textContent =
                data.message + " Total chunks: " + data.total_chunks;

            // Refresh uploaded documents automatically
            await loadDocuments();

            fileInput.value = "";

        } else {
            status.textContent = data.error || "Upload failed.";
        }

    } catch (error) {

        console.error("Upload error:", error);
        status.textContent = "Upload failed.";
    }
}




async function loadDocuments() {

    try {

        const response = await fetch("/documents");
        const data = await response.json();

        const list = document.getElementById("documents-list");
        const select = document.getElementById("document-select");

        list.innerHTML = "";
        select.innerHTML = "";

        // Default option
        const defaultOption = document.createElement("option");
        defaultOption.value = "";
        defaultOption.textContent = "All Documents (AI Agent)";
        select.appendChild(defaultOption);

        if (!data.documents || data.documents.length === 0) {
            list.textContent = "No documents uploaded yet.";
            return;
        }

        data.documents.forEach(doc => {

            // Display uploaded document
            const item = document.createElement("div");
            item.className = "document-item";

            const filename = document.createElement("span");
            filename.textContent =
                `${doc.filename} (${doc.total_chunks} chunks)`;

            const button = document.createElement("button");
            button.textContent = "Delete";

            button.onclick = () => {
                deleteDocument(doc.document_id);
            };

            item.appendChild(filename);
            item.appendChild(button);
            list.appendChild(item);

            // Add document to dropdown
            const option = document.createElement("option");
            option.value = doc.document_id;
            option.textContent = doc.filename;

            select.appendChild(option);

        });

    } catch (error) {
        console.error("Error loading documents:", error);
    }
}



async function deleteDocument(documentId) {

    if (!confirm("Are you sure you want to delete this document?")) {
        return;
    }

    const response = await fetch(
        `/delete-document/${encodeURIComponent(documentId)}`,
        { method: "DELETE" }
    );

    const data = await response.json();

    alert(data.message || data.error);

    if (response.ok) {
        loadDocuments();
    }
}
document.addEventListener("DOMContentLoaded", loadDocuments);
