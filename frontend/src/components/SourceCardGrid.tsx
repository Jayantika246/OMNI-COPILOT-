import type { Source } from '../types';
import SourceCard from './SourceCard';
import styles from './SourceCardGrid.module.css';

interface SourceCardGridProps {
  sources: Source[];
  activeFilter?: 'all' | 'docs' | 'mail' | 'calendar';
}

export default function SourceCardGrid({ sources, activeFilter = 'all' }: SourceCardGridProps) {
  if (!sources || sources.length === 0) {
    return null;
  }

  // Filter sources based on active filter
  const filterSources = (sources: Source[]): Source[] => {
    if (activeFilter === 'all') {
      return sources;
    }

    const filterMap: Record<string, Source['tool'][]> = {
      docs: ['drive', 'notion'],
      mail: ['gmail'],
      calendar: ['calendar'],
    };

    const allowedTools = filterMap[activeFilter] || [];
    return sources.filter(source => allowedTools.includes(source.tool));
  };

  const filteredSources = filterSources(sources);

  if (filteredSources.length === 0) {
    return null;
  }

  return (
    <div className={styles.sourceCardGrid}>
      {filteredSources.map((source, index) => (
        <SourceCard key={index} source={source} />
      ))}
    </div>
  );
}
