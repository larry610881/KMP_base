export interface User {
    id: number;
    username: string;
    email: string;
    is_superuser: boolean;
    permissions: string[];
}

export interface LoginResponse {
    access_token: string;
    token_type: string;
}
