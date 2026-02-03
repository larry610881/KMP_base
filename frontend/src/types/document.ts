export interface Document {
    id: number;
    filename: string;
    content_type: string;
    size: number;
    storage_path: string;
    created_at: string; // ISO String
}

export interface DocumentUploadResponse {
    id: number;
    filename: string;
    content_type: string;
    size: number;
}
