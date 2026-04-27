const API_URL = "http://127.0.0.1:5000"; // Flask API URL

export async function predictChurn(features) {
    try {
        const response = await fetch(`${API_URL}/predict`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ features }),
        });

        if (!response.ok) throw new Error("Error predicting churn");
        return await response.json();
    } catch (error) {
        console.error("API Error:", error);
        return { error: "Prediction failed" };
    }
}
