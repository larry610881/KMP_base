import React from 'react';
import { NavLink } from 'react-router-dom';
import { FolderOpen, Users, LayoutDashboard, Settings, LogOut } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { cn } from '../../components/ui/Button'; // Reusing cn utility if exported, or create separate utils

export const Sidebar: React.FC = () => {
    const { user, logout } = useAuth();

    const navItems = [
        { icon: LayoutDashboard, label: '儀表板', href: '/' },
        { icon: FolderOpen, label: '文件管理', href: '/documents' },
        // Only show User Management for Superuser or permitted roles
        ...(user?.is_superuser ? [{ icon: Users, label: '使用者管理', href: '/users' }] : []),
        { icon: Settings, label: '系統設定', href: '/settings' },
    ];

    return (
        <aside className="hidden w-64 flex-col border-r bg-card md:flex">
            <div className="flex h-16 items-center border-b px-6">
                <span className="text-xl font-bold tracking-tight">KMP Platform</span>
            </div>

            <nav className="flex-1 space-y-1 p-4">
                {navItems.map((item) => (
                    <NavLink
                        key={item.href}
                        to={item.href}
                        className={({ isActive }) =>
                            cn(
                                'flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors',
                                isActive
                                    ? 'bg-primary/10 text-primary'
                                    : 'text-muted-foreground hover:bg-accent hover:text-accent-foreground'
                            )
                        }
                    >
                        <item.icon className="h-4 w-4" />
                        {item.label}
                    </NavLink>
                ))}
            </nav>

            <div className="border-t p-4">
                <button
                    onClick={logout}
                    className="flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm font-medium text-red-500 hover:bg-red-500/10 transition-colors"
                >
                    <LogOut className="h-4 w-4" />
                    登出系統
                </button>
            </div>
        </aside>
    );
};
