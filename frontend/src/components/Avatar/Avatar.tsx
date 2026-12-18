import styles from './Avatar.module.css';

interface AvatarProps {
  name: string;
  imageUrl: string | null;
  size?: 'small' | 'medium' | 'large';
}

function getInitial(name: string): string {
  return name.charAt(0).toUpperCase();
}

export default function Avatar({ name, imageUrl, size = 'medium' }: AvatarProps) {
  const className = `${styles.avatar} ${styles[size]}`;

  if (imageUrl) {
    return <img className={className} src={imageUrl} alt={`Avatar de ${name}`} />;
  }

  return (
    <div className={className} aria-hidden="true">
      {getInitial(name)}
    </div>
  );
}