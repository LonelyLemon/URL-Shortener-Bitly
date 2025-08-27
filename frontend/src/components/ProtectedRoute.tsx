import { Navigate } from 'react-router-dom';
import type { ReactNode } from 'react';

import { useAuth } from '../features/auth/hooks/useAuth';

interface ProtectedRouteProps {
    children: ReactNode;
}

const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children }) => {
    const { user, accessToken } = useAuth();
    if (user || accessToken) return children;
    return <Navigate to="/login" />;
};

export default ProtectedRoute;