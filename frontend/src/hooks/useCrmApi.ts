import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '../services/api';

export function useThreadsQuery(filters: {
  category?: string;
  urgency?: string;
  sentiment?: string;
  status?: string;
  search?: string;
  page?: number;
  limit?: number;
}) {
  return useQuery({
    queryKey: ['threads', filters],
    queryFn: () => apiService.getThreads(filters),
    placeholderData: (prev) => prev, // keeps previous page data during loading
  });
}

export function useThreadDetailsQuery(email?: string) {
  return useQuery({
    queryKey: ['threadDetails', email],
    queryFn: () => apiService.getThreadDetails(email!),
    enabled: !!email,
  });
}

export function useRunAgentMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (emailId: number) => apiService.runAgent(emailId),
    onSuccess: (_, emailId) => {
      // Invalidate target caches to pull latest status & logs
      queryClient.invalidateQueries({ queryKey: ['threads'] });
      queryClient.invalidateQueries({ queryKey: ['threadDetails'] });
      queryClient.invalidateQueries({ queryKey: ['analytics'] });
    },
  });
}

export function useReplayScenarioMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (scenarioName: string) => apiService.replayScenario(scenarioName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['threads'] });
      queryClient.invalidateQueries({ queryKey: ['analytics'] });
    },
  });
}

export function useAnalyticsQuery() {
  return useQuery({
    queryKey: ['analytics', 'stats'],
    queryFn: () => apiService.getAnalyticsStats(),
  });
}

export function useCategoryBreakdownQuery() {
  return useQuery({
    queryKey: ['analytics', 'breakdown'],
    queryFn: () => apiService.getCategoryBreakdown(),
  });
}

export function useSentimentTrendQuery(sender?: string, days = 30) {
  return useQuery({
    queryKey: ['analytics', 'sentimentTrend', sender, days],
    queryFn: () => apiService.getSentimentTrend(sender, days),
  });
}

export function useChurnRisksQuery() {
  return useQuery({
    queryKey: ['analytics', 'churnRisks'],
    queryFn: () => apiService.getChurnRisks(),
  });
}

export function useSecurityIncidentsQuery() {
  return useQuery({
    queryKey: ['analytics', 'securityIncidents'],
    queryFn: () => apiService.getSecurityIncidents(),
  });
}
