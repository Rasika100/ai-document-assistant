
const API_URL = "http://127.0.0.1:8000";

// Get HTML elements
const documentSelect = document.getElementById("documentSelect");
const fileInput = document.getElementById("fileInput");
const uploadButton = document.getElementById("uploadButton");
const deleteButton = document.getElementById("deleteButton");
const questionInput = document.getElementById("questionInput");
const sendButton = document.getElementById("sendButton");
const chatArea = document.getElementById("chatArea");


// 1. LOAD DOCUMENTS

async function loadDocuments() {

    console.log("1. loadDocuments started");
    console.log("2. Dropdown element:", documentSelect);

    try {

        const response = await fetch(`${API_URL}/documents`);

        console.log("3. Backend response:", response);

        if (!response.ok) {
            throw new Error("Failed to load documents");
        }

        const data = await response.json();

        console.log("4. Backend data:", data);
        console.log("5. Documents:", data.documents);

        // Clear existing options
        documentSelect.innerHTML =
            '<option value="">Choose a PDF</option>';

        // Add documents to dropdown
        for (const doc of data.documents) {

            console.log("Adding document:", doc.filename);

            const option = document.createElement("option");

            option.value = doc.document_id;
            option.textContent = doc.filename;

            documentSelect.appendChild(option);
        }

        console.log("6. Final dropdown:", documentSelect.innerHTML);

    } catch (error) {

        console.error("Document loading error:", error);
        alert("Unable to load documents: " + error.message);
    }
}


// 2. UPLOAD DOCUMENT

async function uploadDocument() {

    const file = fileInput.files[0];

    if (!file) {
        alert("Please select a PDF first.");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    uploadButton.disabled = true;
    uploadButton.textContent = "Uploading...";

    try {

        const response = await fetch(`${API_URL}/upload`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed");
        }

        alert(data.message || "Upload successful");

        fileInput.value = "";

        await loadDocuments();

    } catch (error) {

        console.error("Upload error:", error);
        alert(error.message);

    } finally {

        uploadButton.disabled = false;
        uploadButton.textContent = "Upload PDF";
    }
}


// 3. DELETE DOCUMENT

async function deleteDocument() {

    const documentId = documentSelect.value;

    if (!documentId) {
        alert("Please select a document.");
        return;
    }

    if (!confirm("Are you sure you want to delete this document?")) {
        return;
    }

    deleteButton.disabled = true;

    try {

        const response = await fetch(
            `${API_URL}/documents/${documentId}`,
            { method: "DELETE" }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Deletion failed");
        }

        alert(data.message || "Document deleted");

        await loadDocuments();

    } catch (error) {

        console.error("Delete error:", error);
        alert(error.message);

    } finally {

        deleteButton.disabled = false;
    }
}


// 4. DISPLAY CHAT MESSAGES

function displayMessage(message, sender) {
    const messageElement = document.createElement("div");

    messageElement.className =
        sender === "user" ? "user-message" : "bot-message";

    if (sender === "bot") {
        messageElement.innerHTML = DOMPurify.sanitize(
            marked.parse(message)
        );
    } else {
        messageElement.textContent = message;
    }

    chatArea.appendChild(messageElement);
    chatArea.scrollTop = chatArea.scrollHeight;
}

// 5. ASK QUESTION

async function askQuestion() {

    const question = questionInput.value.trim();
    const documentId = documentSelect.value;

    if (!documentId) {
        alert("Please select a document.");
        return;
    }

    if (!question) {
        alert("Please enter a question.");
        return;
    }

    displayMessage(question, "user");

    questionInput.value = "";

    sendButton.disabled = true;
    sendButton.textContent = "Thinking...";

    try {

        const response = await fetch(
            `${API_URL}/ask?question=${encodeURIComponent(question)}&document_id=${encodeURIComponent(documentId)}`,
            { method: "POST" }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Question failed");
        }

        console.log("Question response:", data);

        const answer =
            data.answer ?? data.response ?? data.message;

        displayMessage(
            answer ? answer : JSON.stringify(data),
            "bot"
        );

    } catch (error) {

        console.error("Question error:", error);
        displayMessage("Error: " + error.message, "bot");

    } finally {

        sendButton.disabled = false;
        sendButton.textContent = "Send";
    }
}


// 6. CONNECT BUTTONS

uploadButton.addEventListener("click", uploadDocument);

deleteButton.addEventListener("click", deleteDocument);

sendButton.addEventListener("click", askQuestion);


// 7. LOAD DOCUMENTS WHEN PAGE OPENS

loadDocuments();
