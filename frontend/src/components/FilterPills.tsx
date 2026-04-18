import styles from './FilterPills.module.css';

interface FilterPillsProps {
  activeFilter: 'all' | 'docs' | 'mail' | 'calendar';
  onFilterChange: (filter: 'all' | 'docs' | 'mail' | 'calendar') => void;
}

export default function FilterPills({ activeFilter, onFilterChange }: FilterPillsProps) {
  const filters: Array<{ value: 'all' | 'docs' | 'mail' | 'calendar'; label: string }> = [
    { value: 'all', label: 'All' },
    { value: 'docs', label: 'Docs' },
    { value: 'mail', label: 'Mail' },
    { value: 'calendar', label: 'Calendar' },
  ];

  return (
    <div className={styles.filterPills}>
      {filters.map((filter) => (
        <button
          key={filter.value}
          className={`${styles.pill} ${activeFilter === filter.value ? styles.active : ''}`}
          onClick={() => onFilterChange(filter.value)}
        >
          {filter.label}
        </button>
      ))}
    </div>
  );
}
