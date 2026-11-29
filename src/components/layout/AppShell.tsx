import { useState, type ReactNode } from 'react';
import { Menu } from 'lucide-react';
import { Sidebar } from './Sidebar';

type AppShellProps = {
  children: ReactNode;
  hideSidebarOnDesktop?: boolean;
};

export function AppShell({ children, hideSidebarOnDesktop = false }: AppShellProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="min-h-screen w-full bg-[#e9e7e5] p-1.5 sm:p-2.5 lg:p-3">
      <div className="shadow-window relative flex h-[calc(100vh-0.75rem)] w-full overflow-hidden rounded-[20px] bg-[#fbf9f8] sm:h-[calc(100vh-1.25rem)] lg:h-[calc(100vh-1.5rem)] lg:rounded-[24px]">
        {/* Desktop sidebar */}
        {!hideSidebarOnDesktop && (
          <div className="hidden lg:block">
            <Sidebar />
          </div>
        )}

        {/* Mobile/tablet menu trigger when sidebar is visible on desktop */}
        {!hideSidebarOnDesktop && (
          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            aria-label="Open navigation menu"
            className="focus-ring absolute top-4 left-4 z-30 flex h-9 w-9 items-center justify-center rounded-[11px] border border-[#1c1a22]/8 bg-white/95 text-[#1c1a22] shadow-sm lg:hidden"
          >
            <Menu className="h-4 w-4" />
          </button>
        )}

        {/* Mobile/tablet slide-over sidebar */}
        {mobileOpen && !hideSidebarOnDesktop && (
          <div className="fixed inset-0 z-50 flex lg:hidden">
            <div
              className="fixed inset-0 bg-[#1c1a22]/25 backdrop-blur-[1px]"
              onClick={() => setMobileOpen(false)}
              aria-hidden="true"
            />
            <div className="relative z-10 h-full">
              <Sidebar onCloseMobile={() => setMobileOpen(false)} />
            </div>
          </div>
        )}

        {/* Main view */}
        <main className="relative flex min-w-0 flex-1 flex-col overflow-hidden">
          {children}
        </main>
      </div>
    </div>
  );
}
