import { useEffect, useState } from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import {
  CheckCircle2,
  Database,
  MessageSquare,
  MessageSquareText,
  Plus,
  ScrollText,
  Workflow,
  X,
} from 'lucide-react';
import { getRecentChats } from '../../services/api';
import type { ChatSession } from '../../types';

type SidebarProps = {
  onCloseMobile?: () => void;
};

const NAV_ITEMS = [
  { label: 'Assistant', to: '/', matchPrefix: '/', icon: MessageSquare },
  { label: 'Agent mesh', to: '/mesh/run-prod-today', matchPrefix: '/mesh', icon: Workflow },
  { label: 'Evaluation', to: '/evaluation', matchPrefix: '/evaluation', icon: CheckCircle2 },
  { label: 'Logs', to: '/logs', matchPrefix: '/logs', icon: ScrollText },
  { label: 'Data sources', to: '/sources', matchPrefix: '/sources', icon: Database },
];

export function Sidebar({ onCloseMobile }: SidebarProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const [recentChats, setRecentChats] = useState<ChatSession[]>([]);

  useEffect(() => {
    let active = true;
    getRecentChats()
      .then((chats) => {
        if (active) setRecentChats(chats);
      })
      .catch(() => {
        if (active) setRecentChats([]);
      });
    return () => {
      active = false;
    };
  }, [location.pathname, location.key]);

  const isNavActive = (matchPrefix: string) => {
    if (matchPrefix === '/') {
      return location.pathname === '/' || location.pathname.startsWith('/chat');
    }
    return location.pathname.startsWith(matchPrefix);
  };

  const handleNewChat = () => {
    navigate('/', {
      state: { newChatAt: Date.now() },
    });
    onCloseMobile?.();
  };

  return (
    <aside
      aria-label="Main navigation"
      className="flex h-full w-[236px] shrink-0 flex-col border-r border-[#1c1a22]/6 bg-[#fbf9f8] px-3.5 py-4"
    >
      {/* Brand header */}
      <div className="flex items-center justify-between px-1.5">
        <Link
          to="/"
          onClick={onCloseMobile}
          className="focus-ring flex items-center gap-2.5 rounded-[10px] py-1"
        >
          <span
            aria-hidden="true"
            className="flex h-7 w-7 items-center justify-center rounded-[9px] shadow-sm"
            style={{
              background: 'linear-gradient(135deg, #f1c3a8 0%, #8fa3f2 100%)',
            }}
          >
            <svg viewBox="0 0 18 18" className="h-4 w-4 text-white" fill="none">
              <rect x="3" y="8" width="2.6" height="6" rx="1.2" fill="currentColor" />
              <rect x="7.7" y="4.5" width="2.6" height="9.5" rx="1.2" fill="currentColor" />
              <rect x="12.4" y="6.5" width="2.6" height="7.5" rx="1.2" fill="currentColor" />
            </svg>
          </span>
          <span className="text-[14px] font-bold tracking-tight text-[#1c1a22]">
            Shopfloor Assistant
          </span>
        </Link>

        {onCloseMobile && (
          <button
            type="button"
            onClick={onCloseMobile}
            aria-label="Close navigation menu"
            className="focus-ring rounded-[8px] p-1 text-[#5f5955] hover:bg-[#1c1a22]/5 lg:hidden"
          >
            <X className="h-4 w-4" />
          </button>
        )}
      </div>

      {/* New chat button */}
      <button
        type="button"
        onClick={handleNewChat}
        className="focus-ring mt-4 flex w-full items-center gap-2 rounded-[13px] border border-[#1c1a22]/6 bg-white px-3.5 py-2.5 text-left text-[13px] font-semibold text-[#1c1a22] shadow-[0_6px_18px_-6px_rgba(28,26,34,0.08)] transition hover:bg-[#ffffff]/80 active:scale-[0.99]"
      >
        <Plus className="h-4 w-4 text-[#3f4fb0]" />
        <span>New chat</span>
      </button>

      {/* Primary nav links */}
      <nav className="mt-4 space-y-0.5">
        {NAV_ITEMS.map((item) => {
          const active = isNavActive(item.matchPrefix);
          const Icon = item.icon;
          return (
            <NavLink
              key={item.label}
              to={item.to}
              onClick={onCloseMobile}
              className={`focus-ring flex items-center gap-2.5 rounded-[11px] px-3 py-2 text-[13.5px] transition ${
                active
                  ? 'bg-[#f1ece7] font-semibold text-[#1c1a22]'
                  : 'font-medium text-[#1c1a22]/80 hover:bg-[#f1ece7]/55 hover:text-[#1c1a22]'
              }`}
            >
              <Icon
                className={`h-4 w-4 shrink-0 ${
                  active ? 'text-[#1c1a22]' : 'text-[#5f5955]'
                }`}
              />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Recent chats */}
      <div className="mt-6 flex-1 overflow-y-auto px-1">
        <div className="px-2 text-[10.5px] font-semibold tracking-[0.08em] text-[#5f5955] uppercase">
          Recent
        </div>
        <div className="mt-2 space-y-1.5">
          {recentChats.length === 0 ? (
            <p className="px-2 text-[12px] text-[#5f5955]/80">No recent chats</p>
          ) : (
            recentChats.map((chat) => (
              <Link
                key={chat.id}
                to={`/chat/${chat.id}`}
                onClick={onCloseMobile}
                className="focus-ring flex items-start gap-2 rounded-[10px] px-2 py-1.5 transition hover:bg-[#f1ece7]/65"
              >
                <MessageSquareText className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#5f5955]/80" />
                <div className="min-w-0">
                  <div className="truncate text-[13px] font-semibold text-[#1c1a22]">
                    {chat.title}
                  </div>
                  <div className="truncate text-[11.5px] text-[#5f5955]">{chat.subtitle}</div>
                </div>
              </Link>
            ))
          )}
        </div>
      </div>

      {/* User footer */}
      <div className="mt-3 flex items-center gap-2.5 border-t border-[#1c1a22]/6 px-1.5 pt-3.5">
        <div
          aria-hidden="true"
          className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[#1c1a35] text-[12px] font-semibold text-white"
        >
          A
        </div>
        <div className="min-w-0">
          <div className="truncate text-[13px] font-semibold text-[#1c1a22]">Amitesh</div>
          <div className="truncate text-[11.5px] text-[#5f5955]">Digital team</div>
        </div>
      </div>
    </aside>
  );
}
