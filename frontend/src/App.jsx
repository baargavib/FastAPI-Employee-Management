
import { useState } from "react";
import api from "./api";
import "./App.css";

function App() {
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [message, setMessage] = useState("");
    const [currentUser, setCurrentUser] = useState(null);
    const [loading, setLoading] = useState(false);

    // LOGIN
    const handleLogin = async (e) => {
        e.preventDefault();

        setLoading(true);
        setMessage("");

        try {
            const response = await api.post("/users/login", {
                username: username,
                password: password
            });

            const token = response.data.access_token;

            localStorage.setItem("access_token", token);

            // Get logged-in user's profile
            const profileResponse = await api.get("/users/me");

            setCurrentUser(profileResponse.data);
            setMessage("Login successful!");

        } catch (error) {
            localStorage.removeItem("access_token");

            setCurrentUser(null);

            setMessage(
                error.response?.data?.detail ||
                "Unable to connect to server"
            );
        } finally {
            setLoading(false);
        }
    };

    // LOGOUT
    const handleLogout = () => {
        localStorage.removeItem("access_token");
        setCurrentUser(null);
        setUsername("");
        setPassword("");
        setMessage("Logged out successfully");
    };

    return (
        <div style={{ padding: "40px", maxWidth: "450px", margin: "auto" }}>
            <h1>Employee Management System</h1>

            {!currentUser ? (
                <form onSubmit={handleLogin}>
                    <h2>Login</h2>

                    <div>
                        <label>Username</label>
                        <input
                            type="text"
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            required
                        />
                    </div>

                    <br />

                    <div>
                        <label>Password</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>

                    <br />

                    <button type="submit" disabled={loading}>
                        {loading ? "Logging in..." : "Login"}
                    </button>
                </form>
            ) : (
                <div>
                    <h2>Welcome, {currentUser.username}!</h2>

                    <p>Email: {currentUser.email}</p>

                    <button onClick={handleLogout}>
                        Logout
                    </button>
                </div>
            )}

            <p>{message}</p>
        </div>
    );
}

export default App;
