import React, { useMemo } from 'react';
import { ServiceList, StaffList } from '../../api/model';

// Define the time slot structure based on the API design
interface TimeSlot {
  start_time: string;
  end_time: string;
  available: boolean;
  staff: StaffList[];
}

interface AvailabilityMatrixProps {
  service: ServiceList;
  matrix: { [date: string]: { [time: string]: TimeSlot } };
  selectedDate: string | null;
  selectedTime: string | null;
  onTimeSlotSelect: (date: string, time: string, slot: TimeSlot) => void;
  loading?: boolean;
  slotDuration?: number;
}

const AvailabilityMatrix: React.FC<AvailabilityMatrixProps> = ({
  service,
  matrix,
  selectedDate,
  selectedTime,
  onTimeSlotSelect,
  loading = false,
  slotDuration = 30
}) => {
  // Calculate required slots for the service
  const requiredSlots = useMemo(() => {
    return Math.ceil(service.duration / slotDuration);
  }, [service.duration, slotDuration]);

  // Get sorted dates and times
  const dates = useMemo(() => {
    return Object.keys(matrix).sort();
  }, [matrix]);

  const timeSlots = useMemo(() => {
    if (dates.length === 0) return [];
    const firstDate = dates[0];
    return Object.keys(matrix[firstDate] || {}).sort();
  }, [matrix, dates]);

  // Check if a time slot can accommodate the service duration
  const canAccommodateService = (date: string, startTime: string): boolean => {
    const startIndex = timeSlots.indexOf(startTime);
    if (startIndex === -1) return false;

    // Check if we have enough consecutive available slots
    for (let i = 0; i < requiredSlots; i++) {
      const slotIndex = startIndex + i;
      if (slotIndex >= timeSlots.length) return false;
      
      const slotTime = timeSlots[slotIndex];
      const slot = matrix[date]?.[slotTime];
      if (!slot || !slot.available) return false;
    }
    return true;
  };

  const isAfterCutoff = (date: string, startTime: string): boolean => {
    const slotDateTime = new Date(`${date}T${startTime}`);
    const cutoff = Date.now() + 60 * 60 * 1000; // require 1 hour lead time
    return slotDateTime.getTime() >= cutoff;
  };

  // Get the slots that would be occupied by this service
  const getOccupiedSlots = (date: string, startTime: string): string[] => {
    const startIndex = timeSlots.indexOf(startTime);
    if (startIndex === -1) return [];

    const occupiedSlots = [];
    for (let i = 0; i < requiredSlots; i++) {
      const slotIndex = startIndex + i;
      if (slotIndex < timeSlots.length) {
        occupiedSlots.push(timeSlots[slotIndex]);
      }
    }
    return occupiedSlots;
  };

  // Format date for display
  const formatDate = (dateStr: string): string => {
    const date = new Date(dateStr);
    const weekdays = ['日', '月', '火', '水', '木', '金', '土'];
    const month = date.getMonth() + 1;
    const day = date.getDate();
    const weekday = weekdays[date.getDay()];
    return `${month}/${day}(${weekday})`;
  };

  // Format time for display
  const formatTime = (timeStr: string): string => {
    return timeStr.slice(0, 5); // "09:30:00" -> "09:30"
  };

  if (loading) {
    return (
      <div className="space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">日時を選択してください</h2>
        <div className="animate-pulse">
          <div className="bg-gray-200 rounded-lg h-64"></div>
        </div>
      </div>
    );
  }

  if (dates.length === 0) {
    return (
      <div className="space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">日時を選択してください</h2>
        <div className="text-center py-8">
          <p className="text-gray-500">利用可能な時間枠がありません</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-xl font-semibold text-gray-900">日時を選択してください</h2>
        <p className="text-sm text-gray-600 mt-1">
          {service.name} ({service.duration}分) - 
          {requiredSlots > 1 && ` ${requiredSlots}つの時間枠を使用します`}
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full border border-gray-200 rounded-lg">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider border-b">
                時間
              </th>
              {dates.map((date) => (
                <th
                  key={date}
                  className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider border-b border-l"
                >
                  {formatDate(date)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {timeSlots.map((time) => (
              <tr key={time}>
                <td className="px-4 py-3 text-sm font-medium text-gray-900 border-r">
                  {formatTime(time)}
                </td>
                {dates.map((date) => {
                  const slot = matrix[date]?.[time];
                  const meetsCutoff = isAfterCutoff(date, time);
                  const canBook = meetsCutoff && canAccommodateService(date, time);
                  const occupiedSlots = getOccupiedSlots(date, time);
                  const isSelected = selectedDate === date && selectedTime === time;
                  const isOccupiedBySelection = selectedDate === date && selectedTime && 
                    occupiedSlots.includes(time) && selectedTime !== time;

                  return (
                    <td key={`${date}-${time}`} className="px-2 py-2 border-l">
                      <button
                        className={`
                          w-full h-10 rounded text-sm font-medium transition-all duration-200
                          ${isSelected
                            ? 'bg-blue-500 text-white ring-2 ring-blue-300'
                            : isOccupiedBySelection
                            ? 'bg-blue-100 text-blue-700 border border-blue-300'
                            : !slot || !slot.available
                            ? 'bg-gray-100 text-gray-400 cursor-not-allowed border border-gray-200'
                            : !meetsCutoff
                            ? 'bg-gray-100 text-gray-400 cursor-not-allowed border border-gray-200'
                            : canBook
                            ? 'bg-green-100 text-green-800 hover:bg-green-200 border border-green-300'
                            : 'bg-yellow-100 text-yellow-800 border border-yellow-300'
                          }
                        `}
                        onClick={() => {
                          if (canBook && slot) {
                            onTimeSlotSelect(date, time, slot);
                          }
                        }}
                        disabled={!canBook || !slot}
                        title={
                          !slot
                            ? '利用不可'
                            : !slot.available
                            ? '予約済み'
                            : !meetsCutoff
                            ? '予約の受付は開始1時間前までです'
                            : !canBook
                            ? `${service.duration}分のサービスには時間が不足しています`
                            : `予約可能 (${slot.staff.length}名のスタッフが対応可能)`
                        }
                      >
                        {!slot
                          ? '×'
                          : !slot.available
                          ? '×'
                          : !meetsCutoff
                          ? '×'
                          : canBook
                          ? '○'
                          : '△'
                        }
                      </button>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center space-x-6 text-sm">
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-green-100 border border-green-300 rounded"></div>
          <span className="text-gray-600">予約可能</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-yellow-100 border border-yellow-300 rounded"></div>
          <span className="text-gray-600">時間不足</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-gray-100 border border-gray-200 rounded"></div>
          <span className="text-gray-600">予約済み</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 bg-blue-500 rounded"></div>
          <span className="text-gray-600">選択中</span>
        </div>
      </div>
    </div>
  );
};

export default AvailabilityMatrix;
