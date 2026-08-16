import { useState, useEffect, useCallback } from 'react';
import Sidebar from './components/Sidebar';
import ChatPanel from './components/ChatPanel';
import RepoManager from './components/RepoManager';
import { listRepos, deleteRepo } from './api/client';

export default function App() {
  const [repos, setRepos] = useState([]);
  const [selectedRepo, setSelectedRepo] = useState(null);
  const [showAddRepo, setShowAddRepo] = useState(false);
  const [messages, setMessages] = useState({});

  // Fetch repos on mount
  const fetchRepos = useCallback(async () => {
    try {
      const res = await listRepos();
      setRepos(res.data);
    } catch (err) {
      console.error('Failed to fetch repos:', err);
    }
  }, []);

  useEffect(() => {
    fetchRepos();
  }, [fetchRepos]);

  // Poll for repo status updates every 3 seconds
  useEffect(() => {
    const hasProcessing = repos.some(
      (r) => ['pending', 'cloning', 'parsing', 'embedding'].includes(r.status)
    );
    if (!hasProcessing) return;

    const interval = setInterval(fetchRepos, 3000);
    return () => clearInterval(interval);
  }, [repos, fetchRepos]);

  const handleDeleteRepo = async (id) => {
    try {
      await deleteRepo(id);
      setRepos((prev) => prev.filter((r) => r.id !== id));
      if (selectedRepo?.id === id) {
        setSelectedRepo(null);
      }
    } catch (err) {
      console.error('Failed to delete repo:', err);
    }
  };

  const handleRepoAdded = () => {
    setShowAddRepo(false);
    fetchRepos();
  };

  // Get or initialize messages for a repo
  const repoMessages = selectedRepo ? (messages[selectedRepo.id] || []) : [];

  const addMessage = (repoId, message) => {
    setMessages((prev) => ({
      ...prev,
      [repoId]: [...(prev[repoId] || []), message],
    }));
  };

  return (
    <div className="app-layout">
      <Sidebar
        repos={repos}
        selectedRepo={selectedRepo}
        onSelectRepo={setSelectedRepo}
        onDeleteRepo={handleDeleteRepo}
        onAddRepo={() => setShowAddRepo(true)}
      />
      <main className="main-content">
        {selectedRepo ? (
          <ChatPanel
            repo={selectedRepo}
            messages={repoMessages}
            onAddMessage={(msg) => addMessage(selectedRepo.id, msg)}
          />
        ) : (
          <div className="no-repo-state">
            <div className="logo-large">🚀</div>
            <h2>Welcome to DevPilot</h2>
            <p>Select a repository or add one to get started</p>
            <div className="features-grid">
              <div className="feature-card">
                <div className="feature-icon">🔍</div>
                <h3>Code Search</h3>
                <p>Find where anything is handled in your codebase</p>
              </div>
              <div className="feature-card">
                <div className="feature-icon">🐛</div>
                <h3>Bug Analysis</h3>
                <p>Understand why APIs return errors</p>
              </div>
              <div className="feature-card">
                <div className="feature-icon">📝</div>
                <h3>Documentation</h3>
                <p>Auto-generate docs from code</p>
              </div>
              <div className="feature-card">
                <div className="feature-icon">🧪</div>
                <h3>Test Generation</h3>
                <p>Create unit tests automatically</p>
              </div>
            </div>
          </div>
        )}
      </main>

      {showAddRepo && (
        <RepoManager
          onClose={() => setShowAddRepo(false)}
          onRepoAdded={handleRepoAdded}
        />
      )}
    </div>
  );
}
