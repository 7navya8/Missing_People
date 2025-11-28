import axios from "axios";

// IMPORTANT: use your laptop's LAN IP (shown in Flask logs when backend starts)
// Example: "http://10.1.9.181:5000"
const API_BASE = "http://127.0.0.1:5000";

export const getMissingPeople = () => {
  return axios.get(`${API_BASE}/api/missing`);
};

export const addMissingPerson = (formData) => {
  return axios.post(`${API_BASE}/api/missing`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};



