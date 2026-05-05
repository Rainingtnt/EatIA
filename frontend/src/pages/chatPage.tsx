import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { FiSend, FiArrowLeft } from "react-icons/fi";
import ReactMarkdown from "react-markdown";

const ChatPage = () => {
  const navigate = useNavigate();
  const [input, setInput] = useState("");

  const [messages, setMessages] = useState([
    {
      text: "Bonjour ! Comment puis-je vous aider aujourd'hui ?",
      sender: "bot",
    }
  ]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMsg = {
      text: input,
      sender: "user",
    };

    setMessages((prev) => [...prev, userMsg]);
    const userInput = input;
    setInput("");

    try {
      const res = await fetch("http://localhost:5000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({message: userInput}),
      });

      const data = await res.json();

      const botMsg = {
        text: data.reply,
        sender: "bot",
      };

      setMessages((prev) => [...prev, botMsg]);

      console.log("Bot reply:", data.reply);
    } catch (error) {
      console.error("Erreur:", error);
    }
  };

  return (
    <div className="flex flex-col h-screen w-full max-w-4xl mx-auto">
      <div className="flex items-center justify-between px-6 py-4 border-b border-white/10 shrink-0">
        <button
          onClick={() => navigate("/")}
          className="flex items-center gap-2 text-sm text-secondary hover:text-white transition-colors"
        >
          <FiArrowLeft /> Retour
        </button>
        <div className="flex items-center gap-4">
          <button
            onClick={() => navigate("/card")}
            className="px-4 py-2 bg-white/5 border border-white/10 rounded-full text-xs font-bold uppercase tracking-widest hover:bg-accent-yellow hover:text-black transition-all"
          >
            Voir le Menu
          </button>
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg border border-accent-yellow flex items-center justify-center bg-black">
              <div className="w-3 h-3 rounded-sm bg-accent-maroon rotate-45"></div>
            </div>
            <span className="text-lg font-bold italic tracking-tighter">
              EatIA
            </span>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 space-y-8 scroll-smooth">
        {messages.map((msg, index) => (
          <div key={index} className="w-full flex flex-col">
            {msg.sender === "user" ? (
              <div className="self-end bg-white/10 text-white px-5 py-3 rounded-2xl rounded-tr-none max-w-[80%] border border-white/5">
                <ReactMarkdown>{msg.text}</ReactMarkdown>
              </div>
            ) : (
              <div className="text-secondary leading-relaxed max-w-[90%]">
                <ReactMarkdown>{msg.text}</ReactMarkdown>
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="p-6 shrink-0">
        <div className="relative max-w-3xl mx-auto">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            type="text"
            placeholder="Écrivez votre message..."
            className="w-full bg-white/5 border border-white/10 rounded-full px-6 py-4 pr-16 focus:outline-none focus:border-accent-yellow/50 transition-all placeholder:text-white/20"
          />

          <button
            onClick={sendMessage}
            className="absolute right-3 top-1/2 -translate-y-1/2 w-10 h-10 bg-white text-black rounded-full flex items-center justify-center hover:bg-accent-yellow transition-colors"
          >
            <FiSend size={18} />
          </button>
        </div>

        <p className="text-[10px] text-center text-white/20 mt-3 uppercase tracking-widest">
          IA Locale — aucune donnée envoyée sur le cloud
        </p>
      </div>
    </div>
  );
};

export default ChatPage;
