import type { Metadata } from 'next'
import './globals.css'
import Navbar from '../components/Navbar'

export const metadata: Metadata = {
  title: 'NeuroGuard AI Safety Platform',
  description: 'Advanced Multi-Agent AI Safety Audit System',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="neural-grid min-h-screen">
        <div className="scan-line" />
        <Navbar />
        <main className="pt-16 min-h-screen relative z-10">
          {children}
        </main>
      </body>
    </html>
  )
}
