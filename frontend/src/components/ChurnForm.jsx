import React, { useState } from "react";
import axios from "axios";
import { Bar } from "react-chartjs-2";

const ChurnForm = () => {
    const [formData, setFormData] = useState({});
    const [loading, setLoading] = useState(false);
    const [prediction, setPrediction] = useState(null);

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            const response = await axios.post("http://localhost:5000/predict", formData);
            setPrediction(response.data);
        } catch (error) {
            console.error("Error fetching prediction", error);
        }
        setLoading(false);
    };

    return (
        <div className="max-w-lg mx-auto bg-white p-6 rounded-lg shadow-lg">
            <h2 className="text-2xl font-semibold mb-4">Customer Churn Prediction</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
                <input type="text" name="feature1" placeholder="Feature 1" onChange={handleChange} className="w-full p-2 border rounded" />
                <input type="text" name="feature2" placeholder="Feature 2" onChange={handleChange} className="w-full p-2 border rounded" />
                <button type="submit" className="w-full bg-blue-600 text-white py-2 rounded">Predict</button>
            </form>

            {loading && <p className="text-blue-500 text-center mt-4">Loading...</p>}

            {prediction && (
                <div className="mt-6 p-4 border rounded-lg">
                    <h3 className="text-xl font-semibold mb-2">Prediction Result:</h3>
                    <p className={`p-2 rounded text-lg ${prediction.churn_probability > 0.5 ? "text-red-600" : "text-green-600"}`}>
                        {prediction.churn_probability > 0.5 ? "High Churn Risk" : "Low Churn Risk"}
                    </p>

                    <Bar
                        data={{
                            labels: ["Churn Probability"],
                            datasets: [
                                {
                                    label: "Churn Probability",
                                    data: [prediction.churn_probability * 100],
                                    backgroundColor: prediction.churn_probability > 0.5 ? "red" : "green",
                                },
                            ],
                        }}
                        options={{ responsive: true }}
                    />
                </div>
            )}
        </div>
    );
};

export default ChurnForm;
