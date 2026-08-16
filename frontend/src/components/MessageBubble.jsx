import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { oneDark } from 'react-syntax-highlighter/dist/esm/styles/prism';

export default function MessageBubble({ message }) {
  const { role, content, sources } = message;

  return (
    <div className={`message ${role}`}>
      <div className="message-avatar">
        {role === 'assistant' ? '🚀' : '👤'}
      </div>
      <div className="message-body">
        <div className="message-content">
          {role === 'assistant' ? (
            <ReactMarkdown
              components={{
                code({ node, inline, className, children, ...props }) {
                  const match = /language-(\w+)/.exec(className || '');
                  return !inline && match ? (
                    <SyntaxHighlighter
                      style={oneDark}
                      language={match[1]}
                      PreTag="div"
                      customStyle={{
                        margin: '8px 0',
                        borderRadius: '8px',
                        fontSize: '0.82rem',
                      }}
                      {...props}
                    >
                      {String(children).replace(/\n$/, '')}
                    </SyntaxHighlighter>
                  ) : (
                    <code className={className} {...props}>
                      {children}
                    </code>
                  );
                },
              }}
            >
              {content}
            </ReactMarkdown>
          ) : (
            <p>{content}</p>
          )}
        </div>

        {/* Source references */}
        {sources && sources.length > 0 && (
          <div className="message-sources">
            {sources.map((src, i) => (
              <span key={i} className="source-tag" title={`Lines ${src.start_line}-${src.end_line}`}>
                📄 {src.file_path}:{src.start_line}-{src.end_line}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
