import styles from './MessageContent.module.css';

interface MessageContentProps {
  content: string;
}

export default function MessageContent({ content }: MessageContentProps) {
  return <p className={styles.content}>{content}</p>;
}