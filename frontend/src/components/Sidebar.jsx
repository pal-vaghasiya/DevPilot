export default function Sidebar({ repos, selectedRepo, onSelectRepo, onDeleteRepo, onAddRepo }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <span className="logo-icon">🚀</span>
          <h1>DevPilot</h1>
        </div>
        <div className="sidebar-subtitle">AI Code Assistant</div>
      </div>

      <div className="sidebar-section-title">Repositories</div>

      <div className="sidebar-repos">
        {repos.length === 0 && (
          <div style={{ padding: '16px', textAlign: 'center' }}>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem' }}>
              No repositories yet. Add one to start asking questions.
            </p>
          </div>
        )}

        {repos.map((repo) => (
          <div
            key={repo.id}
            className={`repo-item ${selectedRepo?.id === repo.id ? 'active' : ''}`}
            onClick={() => onSelectRepo(repo)}
            id={`repo-item-${repo.id}`}
          >
            <span className={`repo-status-dot ${repo.status}`} title={repo.status} />
            <span className="repo-name">{repo.name}</span>
            <button
              className="repo-delete-btn"
              onClick={(e) => {
                e.stopPropagation();
                onDeleteRepo(repo.id);
              }}
              title="Delete repository"
              id={`delete-repo-${repo.id}`}
            >
              ✕
            </button>
          </div>
        ))}
      </div>

      <div className="sidebar-footer">
        <button className="add-repo-btn" onClick={onAddRepo} id="add-repo-btn">
          <span>+</span> Add Repository
        </button>
      </div>
    </aside>
  );
}
