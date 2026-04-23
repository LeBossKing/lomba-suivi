'use client';

import { useQuery } from '@tanstack/react-query';
import { getClinicians } from '@/lib/auth';

export default function AdminUsersPage(): JSX.Element {
  const usersQuery = useQuery({ queryKey: ['admin-users'], queryFn: getClinicians });

  if (usersQuery.isLoading) {
    return <p>Loading users...</p>;
  }

  if (usersQuery.isError) {
    return <p className="text-red-600">Unable to fetch users.</p>;
  }

  return (
    <section>
      <h1 className="mb-4 text-2xl font-semibold">Admin Users</h1>
      <div className="overflow-x-auto rounded border border-slate-200 bg-white">
        <table className="min-w-full text-sm">
          <thead className="bg-slate-100 text-left">
            <tr>
              <th className="px-4 py-2">ID</th>
              <th className="px-4 py-2">Username</th>
              <th className="px-4 py-2">Active</th>
              <th className="px-4 py-2">Joined</th>
            </tr>
          </thead>
          <tbody>
            {usersQuery.data?.map((user) => (
              <tr key={user.id} className="border-t border-slate-200">
                <td className="px-4 py-2">{user.id}</td>
                <td className="px-4 py-2">{user.username}</td>
                <td className="px-4 py-2">{user.is_active ? 'Yes' : 'No'}</td>
                <td className="px-4 py-2">{new Date(user.date_joined).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
