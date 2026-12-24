import { api } from "./api";

export interface InventoryOptimizationSummary {
  products_simulated: number
  total_demand: number
  fulfilled_demand: number
  lost_sales: number
  service_level_percentage: number
  products_with_stockouts: number
  total_stockout_days: number
  total_replenishment_orders: number
}

export interface DailyDemandForecast {
  date: string
  horizon_day: number
  predicted_demand: number
  predicted_demand_rounded: number
}

export interface DemandForecastingResponse {
  model_name: string
  model_task: string
  horizon_days: number
  history_start_date: string
  history_end_date: string
  forecast: DailyDemandForecast[]
  prediction_note: string
}

export interface DecisionEvidence {
  metric: string
  observed_value: number | string | null
  threshold: number | string | null
  explanation: string
}

export interface DecisionRecommendation {
  decision_id: string
  category: 'supplier_risk' | 'inventory_risk' | 'demand_risk' | 'replenishment'
  priority: 'critical' | 'high' | 'medium' | 'low'
  title: string
  explanation: string
  recommended_action: string
  evidence: DecisionEvidence[]
  entity_type: string
  entity_id: number | string
  data_source: string
  limitations: string[]
}

export interface DecisionIntelligenceResponse {
  total_recommendations: number
  critical_count: number
  high_count: number
  medium_count: number
  low_count: number
  recommendations: DecisionRecommendation[]
  generated_by: string
  data_note: string
}

export interface SupplierMetricsSummary {
  average_reliability: number | null
  reliability_supplier_count: number
  average_lead_time_days: number | null
  lead_time_supplier_count: number
  total_suppliers: number
  completed_deliveries: number
  on_time_deliveries: number
  late_deliveries: number
  on_time_delivery_rate: number | null
}


export async function getInventorySummary(): Promise<InventoryOptimizationSummary> {
  const response = await api.get<InventoryOptimizationSummary>("/optimization/inventory/summary");
  return response.data;
}

export async function getDecisionRecommendations(): Promise<DecisionIntelligenceResponse> {
  const response = await api.get<DecisionIntelligenceResponse>("/decision-intelligence/recommendations");
  return response.data;
}

export async function getDemandForecast(horizonDays = 14): Promise<DemandForecastingResponse> {
  const response = await api.post<DemandForecastingResponse>("/forecasts/demand", {
    horizon_days: horizonDays,
  });
  return response.data;
}

export async function getSuppliers(
  skip = 0,
  limit = 50,
  search = "",
  isActive: boolean | undefined = undefined,
) {
  const response = await api.get("/suppliers/", {
    params: {
      skip,
      limit,
      search: search.trim() || undefined,
      is_active: isActive,
    },
  });
  return response.data;
}

export async function getFilteredSupplierCount(
  search = "",
  isActive: boolean | undefined = undefined,
): Promise<number> {
  const response = await api.get("/suppliers/filtered-count", {
    params: {
      search: search.trim() || undefined,
      is_active: isActive,
    },
  });
  return response.data.total;
}

export async function getSupplierCount(): Promise<number> {
  const response = await api.get("/suppliers/count");
  return response.data.total;
}

export async function getActiveSupplierCount(): Promise<number> {
  const response = await api.get("/suppliers/active-count");
  return response.data.active;
}

export async function getSupplierPerformance(supplierId: number) {
  const response = await api.get(`/suppliers/${supplierId}/performance`);
  return response.data;
}

export async function getSupplierRisk(supplierId: number) {
  const response = await api.get(`/suppliers/${supplierId}/risk`);
  return response.data;
}





export async function getSupplierMetricsSummary(): Promise<SupplierMetricsSummary> {
  const response = await api.get<SupplierMetricsSummary>("/suppliers/metrics-summary");
  return response.data;
}


export async function getInventoryRecommendations(
  category?: string,
  limit = 50,
  offset = 0,
) {
  const response = await api.get("/optimization/inventory/recommendations", {
    params: { category, limit, offset },
  });
  return response.data;
}

export async function getInventorySensitivity() {
  const response = await api.get("/optimization/inventory/sensitivity");
  return response.data;
}
