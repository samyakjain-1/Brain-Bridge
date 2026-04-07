export default function StatusBadge({ status }) {
  const labels = {
    normal: 'Normal',
    watch: 'Watch',
    discuss: 'Discuss',
  };

  return (
    <span className={`status-badge ${status || 'normal'}`}>
      <span className="status-dot" />
      {labels[status] || 'Normal'}
    </span>
  );
}
