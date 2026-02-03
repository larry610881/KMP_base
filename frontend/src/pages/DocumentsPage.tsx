import React, { useEffect, useState } from 'react';
import { api } from '../services/api';
import type { Document, DocumentUploadResponse } from '../types/document';
import { Dropzone } from '../components/documents/Dropzone';
import { Card } from '../components/ui/Card';
import { FileText, Download, RefreshCw } from 'lucide-react';
import { Button } from '../components/ui/Button';

export const DocumentsPage: React.FC = () => {
    const [documents, setDocuments] = useState<Document[]>([]);
    const [isLoading, setIsLoading] = useState(true);

    const fetchDocuments = async () => {
        setIsLoading(true);
        try {
            const response = await api.get<Document[]>('/documents/');
            setDocuments(response.data);
        } catch (error) {
            console.error('Failed to fetch documents', error);
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        fetchDocuments();
    }, []);

    const handleUpload = async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);

        await api.post<DocumentUploadResponse>('/documents/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });

        // Refresh list
        fetchDocuments();
    };

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight">文件管理</h1>
                    <p className="text-muted-foreground">管理知識庫中的所有文件。</p>
                </div>
                <Button variant="outline" size="sm" onClick={fetchDocuments} isLoading={isLoading}>
                    <RefreshCw className="mr-2 h-4 w-4" />
                    重新整理
                </Button>
            </div>

            <Card className="p-6">
                <h2 className="text-lg font-semibold mb-4">上傳新文件</h2>
                <Dropzone onUpload={handleUpload} />
            </Card>

            <Card>
                <div className="p-6">
                    <h2 className="text-lg font-semibold mb-4">文件列表</h2>

                    <div className="relative w-full overflow-auto">
                        <table className="w-full caption-bottom text-sm text-left">
                            <thead className="[&_tr]:border-b">
                                <tr className="border-b transition-colors hover:bg-muted/50 data-[state=selected]:bg-muted">
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground">檔名</th>
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground">大小</th>
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground">類型</th>
                                    <th className="h-12 px-4 align-middle font-medium text-muted-foreground text-right">操作</th>
                                </tr>
                            </thead>
                            <tbody className="[&_tr:last-child]:border-0">
                                {documents.length === 0 ? (
                                    <tr>
                                        <td colSpan={4} className="p-4 text-center text-muted-foreground">
                                            尚無文件
                                        </td>
                                    </tr>
                                ) : (
                                    documents.map((doc) => (
                                        <tr key={doc.id} className="border-b transition-colors hover:bg-muted/50 data-[state=selected]:bg-muted">
                                            <td className="p-4 align-middle font-medium">
                                                <div className="flex items-center gap-2">
                                                    <FileText className="h-4 w-4 text-blue-500" />
                                                    {doc.filename}
                                                </div>
                                            </td>
                                            <td className="p-4 align-middle">{(doc.size / 1024).toFixed(2)} KB</td>
                                            <td className="p-4 align-middle">{doc.content_type}</td>
                                            <td className="p-4 align-middle text-right">
                                                <Button variant="ghost" size="sm" disabled>
                                                    <Download className="h-4 w-4" />
                                                </Button>
                                            </td>
                                        </tr>
                                    ))
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>
            </Card>
        </div>
    );
};
