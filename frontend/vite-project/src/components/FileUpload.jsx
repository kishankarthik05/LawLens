import { useState } from "react";

function FileUpload({ onAnalyze, loading }) {
  const [file, setFile] = useState(null);

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];

    if (selectedFile && selectedFile.type === "application/pdf") {
      setFile(selectedFile);
    } else {
      alert("Please upload a PDF file.");
      event.target.value = "";
    }
  };

  const handleAnalyze = () => {
    if (!file) {
      alert("Please select a PDF first.");
      return;
    }

    onAnalyze(file);
  };

  return (
    <div className="upload-card" id="upload">
      <div className="upload-icon">📄</div>

      <h2>Upload Your Document</h2>

      <p>
        Upload your PDF and let LawLens identify the important details.
      </p>

      <label className="upload-area">
        <input
          type="file"
          accept=".pdf,application/pdf"
          onChange={handleFileChange}
        />

        <span className="upload-symbol">⬆</span>

        <strong>
          {file ? file.name : "Click to choose a PDF"}
        </strong>

        <small>PDF files only</small>
      </label>

      {file && (
        <p className="file-status">
          ✓ {file.name} selected
        </p>
      )}

      <button
        className="analyze-button"
        onClick={handleAnalyze}
        disabled={!file || loading}
      >
        {loading ? "Analyzing..." : "Analyze Document →"}
      </button>
    </div>
  );
}

export default FileUpload;