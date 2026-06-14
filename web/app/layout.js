import './globals.css';

export const metadata = {
  title: 'Trending Video Creator',
  description: 'Generate trend and storytelling short-form videos with an AI agent.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
