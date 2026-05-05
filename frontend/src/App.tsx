import { BrowserRouter, Routes, Route } from "react-router-dom";
import HomePage from "./pages/homePage";
import ChatPage from "./pages/chatPage";
import { CardPage } from "./pages/cardPage";

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-black text-white selection:bg-accent-yellow/30">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/chat" element={<ChatPage />} />
          <Route path="/card" element={<CardPage />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;
