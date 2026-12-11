import { useEffect, useState } from "react";
import "./App.css";

// PIN ICON
function PinIcon({ filled = false }) {
  return (
    <svg
      width="17"
      height="17"
      viewBox="0 0 24 24"
      fill={filled ? "currentColor" : "none"}
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="m16 3 5 5-4 1-4 4-1 5-2-2-5 5-1-1 5-5-2-2 5-1 4-4z" />
    </svg>
  );
}

// DELETE ICON
function DeleteIcon() {
  return (
    <svg
      width="17"
      height="17"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M3 6h18" />
      <path d="M8 6V4h8v2" />
      <path d="m19 6-1 14H6L5 6" />
      <path d="M10 11v5M14 11v5" />
    </svg>
  );
}

function App() {
  const [theme, setTheme] = useState(
    localStorage.getItem("lawlens-theme") || "light"
  );

  const [messages, setMessages] = useState([]);

  const [chats, setChats] = useState(() => {
    try {
      return JSON.parse(
        localStorage.getItem("lawlens-chats")
      ) || [];
    } catch {
      return [];
    }
  });

  const [activeChat, setActiveChat] = useState(null);
  const [message, setMessage] = useState("");
  const [file, setFile] = useState(null);

  const [showSettings, setShowSettings] = useState(false);
  const [showMobileMenu, setShowMobileMenu] = useState(false);

  useEffect(() => {
    localStorage.setItem("lawlens-theme", theme);
  }, [theme]);

  useEffect(() => {
    localStorage.setItem(
      "lawlens-chats",
      JSON.stringify(chats)
    );
  }, [chats]);

  // PINNED CHATS
  const pinnedChats = chats.filter((chat) => chat.pinned);

  // NEW CHAT
  function newChat() {
    setMessages([]);
    setActiveChat(null);
    setFile(null);
    setMessage("");
    setShowMobileMenu(false);
  }

  // OPEN CHAT
  function openChat(chat) {
    setActiveChat(chat.id);
    setMessages(chat.messages);
    setFile(null);
    setMessage("");
    setShowMobileMenu(false);
  }

  // PIN OR UNPIN CHAT
  function togglePin(chatId) {
    setChats((previous) =>
      previous.map((chat) =>
        chat.id === chatId
          ? { ...chat, pinned: !chat.pinned }
          : chat
      )
    );
  }

  // SEND MESSAGE
  function sendMessage() {
    if (!message.trim() && !file) return;

    const newMessage = {
      id: Date.now(),
      text: message.trim(),
      file: file ? file.name : null,
      sender: "user",
    };

    const updatedMessages = [...messages, newMessage];
    const chatId = activeChat || Date.now();

    const existingChat = chats.find(
      (chat) => chat.id === chatId
    );

    const updatedChat = {
      id: chatId,
      title:
        existingChat?.title ||
        message.trim().slice(0, 35) ||
        file?.name ||
        "New conversation",
      messages: updatedMessages,
      updatedAt: new Date().toISOString(),
      pinned: existingChat?.pinned || false,
    };

    setMessages(updatedMessages);
    setActiveChat(chatId);

    setChats((previous) => [
      updatedChat,
      ...previous.filter((chat) => chat.id !== chatId),
    ]);

    setMessage("");
    setFile(null);
  }

  // DELETE CHAT
  function deleteChat(chatId) {
    setChats((previous) =>
      previous.filter((chat) => chat.id !== chatId)
    );

    if (activeChat === chatId) {
      setMessages([]);
      setActiveChat(null);
    }
  }

  // CLEAR HISTORY
  function clearHistory() {
    setChats([]);
    setMessages([]);
    setActiveChat(null);
    setShowSettings(false);
  }

  return (
    <div className={`app-container ${theme}`}>

      {/* MOBILE BACKDROP */}

      {showMobileMenu && (
        <div
          className="mobile-backdrop"
          onClick={() => setShowMobileMenu(false)}
        />
      )}

      {/* SIDEBAR */}

      <aside
        className={`sidebar ${
          showMobileMenu ? "mobile-open" : ""
        }`}
      >

        {/* LOGO */}

        <div className="brand">
          <span className="brand-mark">L</span>
          <span>LawLens</span>
        </div>

        {/* PINNED CHATS */}

        <div className="sidebar-section">

          <div className="section-heading">
            <span>Pinned</span>
            <span className="pin-symbol">PIN</span>
          </div>

          <div className="pinned-list">

            {pinnedChats.length === 0 ? (

              <p className="empty-history">
                No pinned conversations
              </p>

            ) : (

              pinnedChats.map((chat) => (

                <div
                  className={`pinned-chat ${
                    activeChat === chat.id ? "active" : ""
                  }`}
                  key={chat.id}
                >

                  <button
                    className="pinned-chat-title"
                    onClick={() => openChat(chat)}
                  >
                    <PinIcon filled />
                    <span>{chat.title}</span>
                  </button>

                  <button
                    className="pinned-unpin"
                    onClick={() => togglePin(chat.id)}
                    title="Unpin conversation"
                    aria-label="Unpin conversation"
                  >
                    <PinIcon />
                  </button>

                </div>

              ))

            )}

          </div>

        </div>

        {/* RECENT CHATS */}

        <div className="sidebar-section recent-section">

          <div className="section-heading">
            <span>Recent Chats</span>
          </div>

          <div className="recent-list">

            {chats.length === 0 ? (

              <p className="empty-history">
                No recent conversations
              </p>

            ) : (

              chats.map((chat) => (

                <div
                  className={`recent-chat ${
                    activeChat === chat.id ? "active" : ""
                  }`}
                  key={chat.id}
                >

                  <button
                    className="recent-chat-title"
                    onClick={() => openChat(chat)}
                  >
                    {chat.title}
                  </button>

                  <div className="chat-actions">

                    {/* PIN BUTTON */}

                    <button
                      className={`chat-action pin-action ${
                        chat.pinned ? "is-pinned" : ""
                      }`}
                      onClick={() => togglePin(chat.id)}
                      title={
                        chat.pinned
                          ? "Unpin conversation"
                          : "Pin conversation"
                      }
                      aria-label={
                        chat.pinned
                          ? "Unpin conversation"
                          : "Pin conversation"
                      }
                    >
                      <PinIcon filled={chat.pinned} />
                    </button>

                    {/* DELETE BUTTON */}

                    <button
                      className="chat-action delete-action"
                      onClick={() => deleteChat(chat.id)}
                      title="Delete conversation"
                      aria-label="Delete conversation"
                    >
                      <DeleteIcon />
                    </button>

                  </div>

                </div>

              ))

            )}

          </div>

        </div>

        {/* SIDEBAR BOTTOM */}

        <div className="sidebar-bottom">

          <button
            className="settings-button"
            onClick={() => {
              setShowSettings(true);
              setShowMobileMenu(false);
            }}
          >
            <span>⚙</span>
            Settings
          </button>

          <div className="account-section">

            <div className="account-avatar">
              U
            </div>

            <div>
              <strong>My Account</strong>
              <small>LawLens User</small>
            </div>

          </div>

        </div>

      </aside>

      {/* MAIN CHAT */}

      <main className="chat-area">

        {/* TOPBAR */}

        <header className="topbar">

          <div className="topbar-left">

            <button
              className="mobile-menu-button"
              onClick={() => setShowMobileMenu(true)}
              aria-label="Open menu"
            >
              ☰
            </button>

            <div className="topbar-title">
              Document Assistant
            </div>

          </div>

          <button
            className="top-new-chat"
            onClick={newChat}
          >
            <span>+</span>
            New Chat
          </button>

        </header>

        {/* CHAT CONTENT */}

        <div className="chat-content">

          {messages.length === 0 ? (

            <div className="welcome-screen">

              <div className="welcome-mark">
                L
              </div>

              <h1>
                Welcome to <span>LawLens</span>
              </h1>

              <p>
                Your intelligent document assistant.
                Upload a document or ask a question
                to get started.
              </p>

            </div>

          ) : (

            <div className="messages-container">

              {messages.map((msg) => (

                <div
                  className="message-row"
                  key={msg.id}
                >

                  <div className="message-avatar">
                    U
                  </div>

                  <div className="message-bubble">

                    {msg.file && (
                      <div className="attached-file">
                        <span>PDF</span>
                        {msg.file}
                      </div>
                    )}

                    {msg.text}

                  </div>

                </div>

              ))}

              <div className="assistant-placeholder">

                <div className="assistant-mark">
                  L
                </div>

                <div>
                  <strong>LawLens</strong>

                  <p>
                    Your message has been displayed.
                    Connect the backend to enable AI
                    responses and document analysis.
                  </p>
                </div>

              </div>

            </div>

          )}

        </div>

        {/* INPUT AREA */}

        <div className="input-section">

          {file && (
            <div className="selected-file">
              <span>{file.name}</span>

              <button onClick={() => setFile(null)}>
                ×
              </button>
            </div>
          )}

          <div className="input-box">

            <label className="upload-button" title="Upload PDF">
              +

              <input
                type="file"
                accept=".pdf,application/pdf"
                onChange={(event) =>
                  setFile(event.target.files?.[0] || null)
                }
              />
            </label>

            <input
              type="text"
              placeholder="Message LawLens..."
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter") {
                  sendMessage();
                }
              }}
            />

            <button
              className="send-button"
              onClick={sendMessage}
              disabled={!message.trim() && !file}
            >
              ↑
            </button>

          </div>

          <p className="input-disclaimer">
            Verify important information against the original document.
          </p>

        </div>

      </main>

      {/* SETTINGS MODAL */}

      {showSettings && (

        <div
          className="modal-overlay"
          onClick={() => setShowSettings(false)}
        >

          <div
            className="settings-modal"
            onClick={(event) => event.stopPropagation()}
          >

            <div className="modal-header">

              <h2>Settings</h2>

              <button onClick={() => setShowSettings(false)}>
                ×
              </button>

            </div>

            <div className="settings-option">

              <div>
                <strong>Appearance</strong>
                <p>Choose your preferred theme.</p>
              </div>

              <select
                value={theme}
                onChange={(event) => setTheme(event.target.value)}
              >
                <option value="light">Light Mode</option>
                <option value="dark">Dark Mode</option>
              </select>

            </div>

            <div className="settings-option">

              <div>
                <strong>Chat History</strong>
                <p>Delete all saved conversations.</p>
              </div>

              <button
                className="clear-button"
                onClick={clearHistory}
              >
                Clear History
              </button>

            </div>

            <div className="modal-footer">
              LawLens · Document Intelligence
            </div>

          </div>

        </div>

      )}

    </div>
  );
}

export default App;