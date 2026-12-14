function AnalysisResult({ result }) {
  if (!result) return null;

  return (
    <section className="results-section">
      <h2>Document Analysis Results</h2>

      <p className="result-description">
        Important information extracted from your document.
      </p>

      <div className="result-grid">
        {Object.entries(result).map(([category, value]) => (
          <div className="result-card" key={category}>
            <h3>{category.replaceAll("_", " ")}</h3>

            {Array.isArray(value) ? (
              <ul>
                {value.map((item, index) => (
                  <li key={index}>
                    {typeof item === "object"
                      ? JSON.stringify(item)
                      : item}
                  </li>
                ))}
              </ul>
            ) : (
              <p>
                {typeof value === "object"
                  ? JSON.stringify(value)
                  : value}
              </p>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}

export default AnalysisResult;