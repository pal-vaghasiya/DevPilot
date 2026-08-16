import { useState } from 'react';
import { addRepo } from '../api/client';

const STEPS = [
  { key: 'pending', label: 'Queued' },
  { key: 'cloning', label: 'Cloning repository...' },
  { key: 'parsing', label: 'Parsing code files...' },
  { key: 'embedding', label: 'Generating embeddings...' },
  { key: 'ready', label: 'Ready!' },
];

export default function RepoManager({ onClose, onRepoAdded }) {
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async () => {
    if (!url.trim()) return;

    // Basic URL validation
    if (!url.includes('github.com/')) {
      setError('Please enter a valid GitHub repository URL');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await addRepo(url.trim());
      onRepoAdded();
    } catch (err) {
      const detail = err.response?.data?.detail || 'Failed to add repository';
      setError(detail);
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      handleSubmit();
    }
    if (e.key === 'Escape') {
      onClose();
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <h2>Add Repository</h2>
        <p>Enter a public GitHub repository URL to ingest and analyze.</p>

        <input
          className="modal-input"
          type="text"
          placeholder="https://github.com/user/repo"
          value={url}
          onChange={(e) => {
            setUrl(e.target.value);
            setError('');
          }}
          onKeyDown={handleKeyDown}
          disabled={loading}
          autoFocus
          id="repo-url-input"
        />

        {error && <div className="modal-error">{error}</div>}

        <div className="modal-actions">
          <button
            className="modal-btn secondary"
            onClick={onClose}
            disabled={loading}
            id="cancel-add-repo"
          >
            Cancel
          </button>
          <button
            className="modal-btn primary"
            onClick={handleSubmit}
            disabled={!url.trim() || loading}
            id="submit-add-repo"
          >
            {loading ? 'Adding...' : 'Add & Ingest'}
          </button>
        </div>
      </div>
    </div>
  );
}
