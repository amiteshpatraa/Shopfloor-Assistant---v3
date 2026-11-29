import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';
import type { ChartSpec } from '../../types';

type ChartViewProps = {
  chart: ChartSpec;
};

export function ChartView({ chart }: ChartViewProps) {
  // Many bars or long names do not fit under a vertical axis, so those bars run sideways.
  const sideways =
    chart.type === 'bar' && (chart.labels.length > 6 || chart.labels.some((l) => l.length > 18));
  const height = sideways
    ? Math.max(205, chart.labels.length * (chart.series.length * 16 + 12) + 30)
    : 205;
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const instance = echarts.init(el);

    const buildOption = (): echarts.EChartsOption => {
      const commonTooltip: echarts.TooltipComponentOption = {
        trigger: 'axis',
        backgroundColor: '#1c1a35',
        borderWidth: 0,
        padding: [8, 12],
        textStyle: {
          color: '#ffffff',
          fontFamily: 'Space Grotesk, sans-serif',
          fontSize: 12,
        },
      };

      const buildXAxisLabels = () => ({
        type: 'category' as const,
        data: chart.labels.map((label, idx) => ({
          value: label,
          textStyle: {
            color: idx === chart.highlightIndex ? '#a04a1c' : '#5f5955',
            fontWeight: idx === chart.highlightIndex ? 700 : 500,
            fontSize: 11.5,
            fontFamily: 'Space Grotesk, sans-serif',
          },
        })),
        axisLine: {
          lineStyle: { color: '#ece8e4', width: 1 },
        },
        axisTick: { show: false },
        axisLabel: {
          interval: 0,
          margin: 12,
        },
      });

      if (chart.type === 'pareto') {
        const barSeries = chart.series[0];
        const lineSeries = chart.series[1];
        return {
          tooltip: commonTooltip,
          grid: { left: 14, right: 38, top: 18, bottom: 32 },
          xAxis: buildXAxisLabels(),
          yAxis: [
            {
              type: 'value',
              show: false,
            },
            {
              type: 'value',
              max: 100,
              min: 0,
              axisLabel: {
                formatter: '{value}%',
                color: '#5f5955',
                fontSize: 10.5,
                fontFamily: 'Space Grotesk, sans-serif',
              },
              splitLine: { show: false },
            },
          ],
          series: [
            {
              name: barSeries?.name ?? 'Defects',
              type: 'bar',
              barWidth: 28,
              data: (barSeries?.values ?? []).map((val, idx) => ({
                value: val,
                itemStyle: {
                  borderRadius: [8, 8, 0, 0],
                  color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: idx === 0 ? '#7485eb' : '#8d9cf0' },
                    { offset: 1, color: '#3f4fb0' },
                  ]),
                },
              })),
            },
            {
              name: lineSeries?.name ?? 'Cumulative %',
              type: 'line',
              yAxisIndex: 1,
              smooth: 0.25,
              symbol: 'circle',
              symbolSize: 6,
              lineStyle: { color: '#a04a1c', width: 2.5 },
              itemStyle: { color: '#a04a1c' },
              data: lineSeries?.values ?? [],
            },
          ],
        };
      }

      if (chart.type === 'line') {
        const lineSeries = chart.series[0];
        return {
          tooltip: commonTooltip,
          grid: { left: 16, right: 16, top: 16, bottom: 32 },
          xAxis: buildXAxisLabels(),
          yAxis: {
            type: 'value',
            splitLine: {
              lineStyle: { color: '#f2eeea', type: 'dashed' },
            },
            axisLabel: {
              color: '#5f5955',
              fontSize: 10.5,
              fontFamily: 'Space Grotesk, sans-serif',
            },
          },
          series: [
            {
              name: lineSeries?.name ?? 'Value',
              type: 'line',
              smooth: 0.35,
              symbol: 'circle',
              symbolSize: 7,
              lineStyle: { color: '#3f4fb0', width: 2.5 },
              itemStyle: { color: '#3f4fb0' },
              areaStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                  { offset: 0, color: 'rgba(63, 79, 176, 0.22)' },
                  { offset: 1, color: 'rgba(63, 79, 176, 0.01)' },
                ]),
              },
              data: lineSeries?.values ?? [],
            },
          ],
        };
      }

      // Default: grouped bar chart matching design/answer.png
      const grouped: echarts.EChartsOption = {
        tooltip: commonTooltip,
        grid: { left: 12, right: 12, top: 14, bottom: 34 },
        xAxis: buildXAxisLabels(),
        yAxis: {
          type: 'value',
          show: false,
          min: 0,
        },
        series: chart.series.map((s) => {
          const isPlan = s.kind === 'plan';
          return {
            name: s.name,
            type: 'bar',
            barWidth: 28,
            barGap: '24%',
            data: s.values.map((val, idx) => {
              if (isPlan) {
                return {
                  value: val,
                  itemStyle: {
                    color: '#dad5cf',
                    borderRadius: [8, 8, 0, 0],
                  },
                };
              }
              const isAlertBar = idx === chart.highlightIndex;
              return {
                value: val,
                itemStyle: {
                  borderRadius: [8, 8, 0, 0],
                  color: isAlertBar
                    ? new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: '#ea9963' },
                        { offset: 1, color: '#c4632f' },
                      ])
                    : new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                        { offset: 0, color: '#788aeb' },
                        { offset: 1, color: '#4252b8' },
                      ]),
                },
              };
            }),
          };
        }),
      };
      if (!sideways) return grouped;
      return {
        ...grouped,
        grid: { left: 4, right: 44, top: 4, bottom: 4, containLabel: true },
        xAxis: { type: 'value', show: false, min: 0 },
        yAxis: { ...buildXAxisLabels(), inverse: true },
        series: (grouped.series as echarts.BarSeriesOption[]).map((s) => ({
          ...s,
          barWidth: 14,
          label: { show: true, position: 'right', color: '#5f5955', fontSize: 11 },
          data: (s.data as { value: number; itemStyle: object }[]).map((d) => ({
            ...d,
            itemStyle: { ...d.itemStyle, borderRadius: [0, 6, 6, 0] },
          })),
        })),
      };
    };

    instance.setOption(buildOption());

    const observer = new ResizeObserver(() => {
      instance.resize();
    });
    observer.observe(el);

    return () => {
      observer.disconnect();
      instance.dispose();
    };
  }, [chart, sideways]);

  return (
    <div
      ref={containerRef}
      role="img"
      aria-label={`${chart.title} chart`}
      className="w-full"
      style={{ height }}
    />
  );
}

