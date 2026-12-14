import { useEffect, useState } from "react";
import "./App.css";

function PinIcon({ filled = false }) {
  return (
    <svg width="17" height="17" viewBox="0 0 24 24"
      fill={filled ? "currentColor" : "none"}
      stroke="currentColor" strokeWidth="1.8"
      strokeLinecap="round" strokeLinejoin="round">
      <path d="m16 3 5 5-4 1-4 4-1 5-2-2-5 5-1-1 5-5-2-2 5-1 4-4z" />
    </svg>
  );
}

function DeleteIcon() {
  return (
    <svg width="17" height="17" viewBox="0 0 24 24"
      fill="none" stroke="currentColor" strokeWidth="1.8"
      strokeLinecap="round" strokeLinejoin="round">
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
      return JSON.parse(localStorage.getItem("lawlens-chats")) || [];
    } catch {
      return [];
    }
  });

  const [activeChat, setActiveChat] = useState(null);
  const [activeDocumentId, setActiveDocumentId] = useState(null);
  const [message, setMessage] = useState("");
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const [showSettings, setShowSettings] = useState(false);
  const [showMobileMenu, setShowMobileMenu] = useState(false);

  useEffect(() => {
    localStorage.setItem("lawlens-theme", theme);
  }, [theme]);

  useEffect(() => {
    localStorage.setItem("lawlens-chats", JSON.stringify(chats));
  }, [chats]);

  const pinnedChats = chats.filter((chat) => chat.pinned);

  function newChat() {
    setMessages([]);
    setActiveChat(null);
    setActiveDocumentId(null);
    setFile(null);
    setMessage("");
    setShowMobileMenu(false);
  }

  function openChat(chat) {
    setActiveChat(chat.id);
    setMessages(chat.messages || []);
    setActiveDocumentId(chat.documentId || null);
    setFile(null);
    setMessage("");
    setShowMobileMenu(false);
  }

  function togglePin(chatId) {
    setChats((previous) =>
      previous.map((chat) =>
        chat.id === chatId
          ? { ...chat, pinned: !chat.pinned }
          : chat
      )
    );
  }

  async function sendMessage() {
    if (loading || (!message.trim() && !file)) return;

    const question = message.trim();
    const selectedFile = file;
    const chatId = activeChat || Date.now();
    const existingChat = chats.find((chat) => chat.id === chatId);

    const userMessage = {
      id: Date.now(),
      text: question || (selectedFile ? "Please analyze this document." : ""),
      file: selectedFile ? selectedFile.name : null,
      sender: "user",
    };

    let conversationMessages = [...messages, userMessage];
    let requestDocumentId = activeDocumentId;

    setMessages(conversationMessages);
    setMessage("");
    setFile(null);
    setLoading(true);

    async function saveMessages(nextMessages, documentId = requestDocumentId) {
      conversationMessages = nextMessages;
      setMessages(nextMessages);
      setActiveDocumentId(documentId);

      const updatedChat = {
        id: chatId,
        title: existingChat?.title ||
          question.slice(0, 35) ||
          selectedFile?.name ||
          "New conversation",
        messages: nextMessages,
        documentId: documentId,
        updatedAt: new Date().toISOString(),
        pinned: existingChat?.pinned || false,
      };

      setActiveChat(chatId);
      setChats((previous) => [
        updatedChat,
        ...previous.filter((chat) => chat.id !== chatId),
      ]);
    }

    try {
      if (selectedFile) {
        const formData = new FormData();
        formData.append("file", selectedFile);

        const uploadResponse = await fetch("/api/upload", {
          method: "POST",
          body: formData,
        });

        const uploadData = await uploadResponse.json();

        if (!uploadResponse.ok) {
          throw new Error(uploadData.detail || "PDF upload failed.");
        }

        if (!uploadData.document_id) {
          throw new Error("The server did not return a document ID.");
        }

        requestDocumentId = uploadData.document_id;

        await saveMessages([
          ...conversationMessages,
          {
            id: Date.now() + 1,
            sender: "assistant",
            text: `Successfully uploaded ${uploadData.filename}. Processed ${uploadData.total_chunks} text chunks. You can now ask questions about this document.`,
            sources: [],
          },
        ], requestDocumentId);
      }

      if (question) {
        if (!requestDocumentId) {
          throw new Error("Please upload a PDF before asking a document question.");
        }

        const response = await fetch("/api/ask", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question,
            document_id: requestDocumentId,
          }),
        });

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.detail || "Failed to generate an answer.");
        }

        await saveMessages([
          ...conversationMessages,
          {
            id: Date.now() + 2,
            sender: "assistant",
            text: data.answer,
            sources: data.sources || [],
          },
        ], requestDocumentId);
      }
    } catch (error) {
      await saveMessages([
        ...conversationMessages,
        {
          id: Date.now() + 3,
          sender: "assistant",
          text: `Error: ${error.message}`,
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function deleteChat(chatId) {
    setChats((previous) =>
      previous.filter((chat) => chat.id !== chatId)
    );

    if (activeChat === chatId) {
      setMessages([]);
      setActiveChat(null);
      setActiveDocumentId(null);
    }
  }

  function clearHistory() {
    setChats([]);
    setMessages([]);
    setActiveChat(null);
    setActiveDocumentId(null);
    setShowSettings(false);
  }

  return (
    <div className={`app-container ${theme}`}>
      {showMobileMenu && (
        <div
          className="mobile-backdrop"
          onClick={() => setShowMobileMenu(false)}
        />
      )}

      <aside className={`sidebar ${showMobileMenu ? "mobile-open" : ""}`}>
        <div className="brand">
          <span className="brand-mark">L</span>
          <span>LawLens</span>
        </div>

        <div className="sidebar-section">
          <div className="section-heading">
            <span>Pinned</span>
            <span className="pin-symbol">PIN</span>
          </div>

          <div className="pinned-list">
            {pinnedChats.length === 0 ? (
              <p className="empty-history">No pinned conversations</p>
            ) : (
              pinnedChats.map((chat) => (
                <div
                  className={`pinned-chat ${activeChat === chat.id ? "active" : ""}`}
                  key={chat.id}
                >
                  <button className="pinned-chat-title" onClick={() => openChat(chat)}>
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

        <div className="sidebar-section recent-section">
          <div className="section-heading">
            <span>Recent Chats</span>
          </div>

          <div className="recent-list">
            {chats.length === 0 ? (
              <p className="empty-history">No recent conversations</p>
            ) : (
              chats.map((chat) => (
                <div
                  className={`recent-chat ${activeChat === chat.id ? "active" : ""}`}
                  key={chat.id}
                >
                  <button className="recent-chat-title" onClick={() => openChat(chat)}>
                    {chat.title}
                  </button>

                  <div className="chat-actions">
                    <button
                      className={`chat-action pin-action ${chat.pinned ? "is-pinned" : ""}`}
                      onClick={() => togglePin(chat.id)}
                      title={chat.pinned ? "Unpin conversation" : "Pin conversation"}
                      aria-label={chat.pinned ? "Unpin conversation" : "Pin conversation"}
                    >
                      <PinIcon filled={chat.pinned} />
                    </button>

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
            <div className="account-avatar">U</div>
            <div>
              <strong>My Account</strong>
              <small>LawLens User</small>
            </div>
          </div>
        </div>
      </aside>

      <main className="chat-area">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu-button"
              onClick={() => setShowMobileMenu(true)}
              aria-label="Open menu"
            >
              ☰
            </button>

            <div className="topbar-title">Document Assistant</div>
          </div>

          <button className="top-new-chat" onClick={newChat}>
            <span>+</span>
            New Chat
          </button>
        </header>

        <div className="chat-content">
          {messages.length === 0 ? (
            <div className="welcome-screen">
              <div className="welcome-mark">L</div>
              <h1>
                Welcome to <span>LawLens</span>
              </h1>
              <p>
                Your intelligent document assistant.
                Upload a document or ask a question to get started.
              </p>
            </div>
          ) : (
            <div className="messages-container">
              {messages.map((msg) => (
                <div
                  className={`message-row ${msg.sender === "assistant" ? "assistant-message" : ""}`}
                  key={msg.id}
                >
                  <div className="message-avatar">
                    {msg.sender === "assistant" ? "L" : "U"}
                  </div>

                  <div className="message-bubble">
                    {msg.file && (
                      <div className="attached-file">
                        <span>PDF</span>
                        {msg.file}
                      </div>
                    )}

                    <div className="message-text">{msg.text}</div>

                    {msg.sources?.length > 0 && (
                      <div className="message-sources">
                        <strong>Sources</strong>
                        {Array.from(
                          new Map(
                            msg.sources.map((source) => [
                              `${source.filename || "Uploaded document"}-${source.page_number ?? "unknown"}`,
                              {
                                filename: source.filename || "Uploaded document",
                                page: source.page_number
                              }
                            ])
                          ).values()
                        ).map((source, index) => (
                          <div key={index} className="source-item">
                            <span className="source-filename">
                              {source.filename}
                            </span>
                            {source.page != null && (
                              <span className="source-page">
                                Page {source.page}
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {loading && (
                <div className="assistant-placeholder">
                  <div className="assistant-mark">L</div>
                  <div>
                    <strong>LawLens</strong>
                    <p>Processing your request...</p>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="input-section">
          {file && (
            <div className="selected-file">
              <span>{file.name}</span>
              <button onClick={() => setFile(null)}>×</button>
            </div>
          )}

          <div className="input-box">
            <label className="upload-button" title="Upload PDF">
              +
              <input
                type="file"
                accept=".pdf,application/pdf"
                onChange={(event) => setFile(event.target.files?.[0] || null)}
              />
            </label>

            <input
              type="text"
              placeholder="Message LawLens..."
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter") sendMessage();
              }}
            />

            <button
              className="send-button"
              onClick={sendMessage}
              disabled={loading || (!message.trim() && !file)}
            >
              ↑
            </button>
          </div>

          <p className="input-disclaimer">
            Verify important information against the original document.
          </p>
        </div>
      </main>

      {showSettings && (
        <div className="modal-overlay" onClick={() => setShowSettings(false)}>
          <div
            className="settings-modal"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="modal-header">
              <h2>Settings</h2>
              <button onClick={() => setShowSettings(false)}>×</button>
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

              <button className="clear-button" onClick={clearHistory}>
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

