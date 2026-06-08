'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Shield, LayoutDashboard, Search, FileText, Activity } from 'lucide-react';

const navItems = [
  { href: '/', label: 'Home', icon: Shield },
  { href: '/audit', label: 'New Audit', icon: Search },
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { href: '/reports', label: 'Reports', icon: FileText },
];

export default function Navbar() {
  const path = usePathname();
  return (
    <nav className="fixed top-0 left-0 right-0 z-50 h-16 glass-card rounded-none border-t-0 border-l-0 border-r-0 border-b border-indigo-500/20">
      <div className="max-w-7xl mx-auto h-full flex items-center justify-between px-6">
        <Link href="/" className="flex items-center gap-3 group">
          <div className="relative">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
              <Shield className="w-4 h-4 text-white" />
            </div>
            <div className="absolute inset-0 rounded-lg bg-indigo-500/30 blur-md group-hover:blur-xl transition-all" />
          </div>
          <span className="font-display font-bold text-lg text-white tracking-tight">
            Neuro<span className="text-indigo-400">Guard</span>
          </span>
          <span className="text-xs text-indigo-400/60 font-mono border border-indigo-500/20 px-2 py-0.5 rounded-full">v2.0</span>
        </Link>

        <div className="flex items-center gap-1">
          {navItems.map(({ href, label, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                path === href
                  ? 'bg-indigo-500/20 text-indigo-300 border border-indigo-500/30'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-white/5'
              }`}
            >
              <Icon className="w-4 h-4" />
              {label}
            </Link>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <div className="pulse-dot bg-emerald-500" />
          <span className="text-xs text-emerald-400 font-mono">SYSTEM ONLINE</span>
        </div>
      </div>
    </nav>
  );
}
