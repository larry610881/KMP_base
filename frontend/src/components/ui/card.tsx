import React from 'react';

export const Card: React.FC<{ children: React.ReactNode; className?: string }> = ({ children, className }) => {
    return (
        <div className={`rounded-xl border bg-card text-card-foreground shadow-sm ${className}`}>
            {children}
        </div>
    );
};
