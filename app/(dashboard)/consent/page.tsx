'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useMutation, useQuery } from '@tanstack/react-query';
import {
  acceptConsent,
  getCurrentConsent,
  getDashboardRouteByRole,
  getStoredRole,
  hasSignedConsent,
  isAuthenticated
} from '@/lib/auth';
import { UserRole } from '@/lib/types';

export default function ConsentPage(): JSX.Element {
  const router = useRouter();
  const role = getStoredRole();

  useEffect(() => {
    if (!isAuthenticated()) {
      router.replace('/login');
      return;
    }

    if (role && role !== UserRole.PATIENT) {
      const destination = getDashboardRouteByRole(role);
      if (destination) {
        router.replace(destination);
      }
      return;
    }

    if (role === UserRole.PATIENT && hasSignedConsent()) {
      router.replace('/patient/dashboard');
    }
  }, [role, router]);

  const consentQuery = useQuery({
    queryKey: ['consent-current'],
    queryFn: getCurrentConsent,
    enabled: role === UserRole.PATIENT && !hasSignedConsent()
  });

  const acceptMutation = useMutation({
    mutationFn: acceptConsent,
    onSuccess: () => {
      router.replace('/patient/dashboard');
    }
  });

  if (role !== UserRole.PATIENT || hasSignedConsent()) {
    return <></>;
  }

  if (consentQuery.isLoading) {
    return <p>Loading consent...</p>;
  }

  if (consentQuery.isError || !consentQuery.data) {
    return <p className="text-red-600">Unable to load consent.</p>;
  }

  const { version, text, text_hash } = consentQuery.data;

  return (
    <section className="mx-auto max-w-3xl rounded-xl bg-white p-6 shadow">
      <h1 className="mb-4 text-2xl font-semibold">Consent</h1>
      <p className="mb-2 text-sm text-slate-600">Version: {version}</p>
      <div className="mb-6 whitespace-pre-wrap rounded border border-slate-200 bg-slate-50 p-4">{text}</div>
      <button
        type="button"
        onClick={() => acceptMutation.mutate({ version, text_hash })}
        disabled={acceptMutation.isPending}
        className="rounded bg-slate-900 px-4 py-2 text-white disabled:opacity-60"
      >
        {acceptMutation.isPending ? 'Accepting...' : 'Accept'}
      </button>
      {acceptMutation.isError ? <p className="mt-3 text-sm text-red-600">Failed to accept consent.</p> : null}
    </section>
  );
}
