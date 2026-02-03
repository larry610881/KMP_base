import React, { useCallback, useState } from 'react';
import { Upload, X, FileText } from 'lucide-react';
import { Button } from '../ui/Button';

interface DropzoneProps {
    onUpload: (file: File) => Promise<void>;
}

export const Dropzone: React.FC<DropzoneProps> = ({ onUpload }) => {
    const [isDragging, setIsDragging] = useState(false);
    const [file, setFile] = useState<File | null>(null);
    const [uploading, setUploading] = useState(false);

    const handleDragOver = useCallback((e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(true);
    }, []);

    const handleDragLeave = useCallback((e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(false);
    }, []);

    const handleDrop = useCallback((e: React.DragEvent) => {
        e.preventDefault();
        setIsDragging(false);
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            setFile(e.dataTransfer.files[0]);
        }
    }, []);

    const handleChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0]);
        }
    }, []);

    const handleUpload = async () => {
        if (!file) return;
        setUploading(true);
        try {
            await onUpload(file);
            setFile(null); // Clear after success
        } catch (error) {
            console.error("Upload failed", error);
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="w-full">
            {!file ? (
                <div
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                    className={`
            border-2 border-dashed rounded-lg p-8 text-center transition-colors cursor-pointer
            ${isDragging ? 'border-primary bg-primary/5' : 'border-muted-foreground/25 hover:border-primary/50'}
          `}
                >
                    <input
                        type="file"
                        className="hidden"
                        id="file-upload"
                        onChange={handleChange}
                    />
                    <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center gap-2">
                        <Upload className="h-10 w-10 text-muted-foreground" />
                        <div>
                            <p className="text-lg font-medium">拖放檔案至此，或點擊上傳</p>
                            <p className="text-sm text-muted-foreground">支援 PDF, TXT, MD 等格式</p>
                        </div>
                    </label>
                </div>
            ) : (
                <div className="border rounded-lg p-4 flex items-center justify-between bg-card text-card-foreground">
                    <div className="flex items-center gap-3">
                        <div className="h-10 w-10 bg-primary/10 rounded flex items-center justify-center">
                            <FileText className="h-5 w-5 text-primary" />
                        </div>
                        <div>
                            <p className="font-medium">{file.name}</p>
                            <p className="text-xs text-muted-foreground">{(file.size / 1024).toFixed(2)} KB</p>
                        </div>
                    </div>
                    <div className="flex items-center gap-2">
                        <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => setFile(null)}
                            disabled={uploading}
                        >
                            <X className="h-4 w-4" />
                        </Button>
                        <Button
                            size="sm"
                            onClick={handleUpload}
                            isLoading={uploading}
                        >
                            上傳
                        </Button>
                    </div>
                </div>
            )}
        </div>
    );
};
