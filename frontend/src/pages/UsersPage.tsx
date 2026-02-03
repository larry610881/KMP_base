import React, { useEffect, useState } from 'react';
import { api } from '../services/api';
import type { User } from '../types/auth'; // Reusing User type
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Modal } from '../components/ui/Modal';
import { Trash2, UserPlus, ShieldAlert } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const UsersPage: React.FC = () => {
    const { user: currentUser } = useAuth();
    const [users, setUsers] = useState<User[]>([]);
    const [isModalOpen, setIsModalOpen] = useState(false);

    // Form State
    const [newUser, setNewUser] = useState({ username: '', email: '', password: '' });
    const [createLoading, setCreateLoading] = useState(false);
    const [error, setError] = useState('');

    const fetchUsers = async () => {
        try {
            const response = await api.get<User[]>('/users/');
            setUsers(response.data);
        } catch (error) {
            console.error('Failed to fetch users', error);
        }
    };

    useEffect(() => {
        fetchUsers();
    }, []);

    const handleCreateUser = async (e: React.FormEvent) => {
        e.preventDefault();
        setCreateLoading(true);
        setError('');

        try {
            await api.post('/users/', newUser);
            setIsModalOpen(false);
            setNewUser({ username: '', email: '', password: '' });
            fetchUsers();
        } catch (err: any) {
            setError(err.response?.data?.detail || '建立失敗');
        } finally {
            setCreateLoading(false);
        }
    };

    const handleDeleteUser = async (userId: number) => {
        if (!window.confirm('確定要刪除此使用者嗎？')) return;

        try {
            await api.delete(`/users/${userId}`);
            fetchUsers();
        } catch (error) {
            console.error('Delete failed', error);
            alert('刪除失敗');
        }
    };

    // Only allow Admin/Superuser to view this page content basically
    // (Though logic protected by API as well)
    if (!currentUser?.is_superuser) {
        return (
            <div className="flex flex-col items-center justify-center py-12 text-muted-foreground">
                <ShieldAlert className="h-12 w-12 mb-4" />
                <p>您沒有權限存取此頁面。</p>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight">使用者管理</h1>
                    <p className="text-muted-foreground">管理系統使用者與權限。</p>
                </div>
                <Button onClick={() => setIsModalOpen(true)}>
                    <UserPlus className="mr-2 h-4 w-4" />
                    新增使用者
                </Button>
            </div>

            <Card>
                <div className="p-6">
                    <div className="relative w-full overflow-auto">
                        <table className="w-full caption-bottom text-sm text-left">
                            <thead className="[&_tr]:border-b">
                                <tr className="border-b transition-colors hover:bg-muted/50 data-[state=selected]:bg-muted">
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground">ID</th>
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground">使用者名稱</th>
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground">Email</th>
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground">角色</th>
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground text-right">操作</th>
                                </tr>
                            </thead>
                            <tbody className="[&_tr:last-child]:border-0">
                                {users.map((u) => (
                                    <tr key={u.id} className="border-b transition-colors hover:bg-muted/50">
                                        <td className="p-4 align-middle">{u.id}</td>
                                        <td className="p-4 align-middle font-medium">{u.username}</td>
                                        <td className="p-4 align-middle">{u.email}</td>
                                        <td className="p-4 align-middle">
                                            {u.is_superuser ? (
                                                <span className="inline-flex items-center rounded-full border border-transparent bg-primary px-2.5 py-0.5 text-xs font-semibold text-primary-foreground shadow hover:bg-primary/80">
                                                    SuperAdmin
                                                </span>
                                            ) : (
                                                <span className="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold text-foreground">
                                                    User
                                                </span>
                                            )}
                                        </td>
                                        <td className="p-4 align-middle text-right">
                                            {/* Prevent deleting self or superadmins (simple toggle) */}
                                            {!u.is_superuser && u.id !== currentUser.id && (
                                                <Button
                                                    variant="danger"
                                                    size="sm"
                                                    onClick={() => handleDeleteUser(u.id)}
                                                >
                                                    <Trash2 className="h-4 w-4" />
                                                </Button>
                                            )}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            </Card>

            <Modal
                isOpen={isModalOpen}
                onClose={() => setIsModalOpen(false)}
                title="建立新使用者"
            >
                <form onSubmit={handleCreateUser} className="space-y-4">
                    <Input
                        label="使用者名稱"
                        value={newUser.username}
                        onChange={(e) => setNewUser({ ...newUser, username: e.target.value })}
                        required
                    />
                    <Input
                        label="Email"
                        type="email"
                        value={newUser.email}
                        onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
                        required
                    />
                    <Input
                        label="密碼"
                        type="password"
                        value={newUser.password}
                        onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
                        required
                    />

                    {error && <p className="text-sm text-red-500">{error}</p>}

                    <div className="flex justify-end gap-2 mt-4">
                        <Button type="button" variant="outline" onClick={() => setIsModalOpen(false)}>
                            取消
                        </Button>
                        <Button type="submit" isLoading={createLoading}>
                            建立
                        </Button>
                    </div>
                </form>
            </Modal>
        </div>
    );
};
