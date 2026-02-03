import React from 'react';
import { useAuth } from '../../context/AuthContext';
import { UserCircle } from 'lucide-react';

export const Navbar: React.FC = () => {
    const { user } = useAuth();

    return (
        <header className="flex h-16 items-center border-b bg-card px-6">
            <div className="ml-auto flex items-center gap-4">
                <div className="flex items-center gap-2">
                    <div className="text-right hidden sm:block">
                        <p className="text-sm font-medium leading-none">{user?.username || 'Guest'}</p>
                        <p className="text-xs text-muted-foreground">{user?.email}</p>
                    </div>
                    <div className="h-8 w-8 bg-primary/10 rounded-full flex items-center justify-center text-primary">
                        <UserCircle className="h-6 w-6" />
                    </div>
                </div>
            </div>
        </header>
    );
};
