'use client';

import { getUser, logoutUser } from '@/lib/auth';

export function useAuth(): {
  role: ReturnType<typeof getUser>['role'];
  isAuthenticated: boolean;
  logout: () => void;
} {
  const user = getUser();

  return {
    role: user.role,
    isAuthenticated: user.isAuthenticated,
    logout: logoutUser
  };
}
