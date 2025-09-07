import React from 'react';
import { ServiceList, StaffList } from '../../api/model';

interface BookingConfirmationProps {
  service: ServiceList;
  selectedStaff: StaffList | null;
  selectedDate: string;
  selectedTime: string;
  duration: number;
  notes: string;
  onNotesChange: (notes: string) => void;
  onConfirm: () => void;
  onCancel: () => void;
  loading?: boolean;
}

const BookingConfirmation: React.FC<BookingConfirmationProps> = ({
  service,
  selectedStaff,
  selectedDate,
  selectedTime,
  duration,
  notes,
  onNotesChange,
  onConfirm,
  onCancel,
  loading = false
}) => {
  // Format date for display
  const formatDate = (dateStr: string): string => {
    const date = new Date(dateStr);
    const weekdays = ['日', '月', '火', '水', '木', '金', '土'];
    const year = date.getFullYear();
    const month = date.getMonth() + 1;
    const day = date.getDate();
    const weekday = weekdays[date.getDay()];
    return `${year}年${month}月${day}日(${weekday})`;
  };

  // Format time for display
  const formatTime = (timeStr: string): string => {
    return timeStr.slice(0, 5); // "09:30:00" -> "09:30"
  };

  // Calculate end time
  const calculateEndTime = (startTime: string, durationMinutes: number): string => {
    const [hours, minutes] = startTime.split(':').map(Number);
    const startMinutes = hours * 60 + minutes;
    const endMinutes = startMinutes + durationMinutes;
    const endHours = Math.floor(endMinutes / 60);
    const endMins = endMinutes % 60;
    return `${endHours.toString().padStart(2, '0')}:${endMins.toString().padStart(2, '0')}`;
  };

  const endTime = calculateEndTime(selectedTime, duration);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold text-gray-900">予約内容の確認</h2>
        <p className="text-sm text-gray-600 mt-1">
          以下の内容で予約を確定しますか？
        </p>
      </div>

      <div className="bg-white border border-gray-200 rounded-lg p-6 space-y-4">
        {/* Service Information */}
        <div className="border-b border-gray-200 pb-4">
          <h3 className="text-lg font-medium text-gray-900 mb-2">サービス</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-600">サービス名</span>
              <span className="font-medium">{service.name}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">施術時間</span>
              <span className="font-medium">{service.duration}分</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">料金</span>
              <span className="font-medium text-lg">¥{parseFloat(service.price).toLocaleString()}</span>
            </div>
          </div>
        </div>

        {/* Date and Time */}
        <div className="border-b border-gray-200 pb-4">
          <h3 className="text-lg font-medium text-gray-900 mb-2">日時</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-600">日付</span>
              <span className="font-medium">{formatDate(selectedDate)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">時間</span>
              <span className="font-medium">
                {formatTime(selectedTime)} - {formatTime(endTime)}
              </span>
            </div>
          </div>
        </div>

        {/* Staff Information */}
        <div className="border-b border-gray-200 pb-4">
          <h3 className="text-lg font-medium text-gray-900 mb-2">担当スタッフ</h3>
          <div className="flex justify-between">
            <span className="text-gray-600">スタッフ</span>
            <span className="font-medium">
              {selectedStaff ? selectedStaff.name : '指定なし（自動割り当て）'}
            </span>
          </div>
        </div>

        {/* Notes */}
        <div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">備考</h3>
          <textarea
            value={notes}
            onChange={(e) => onNotesChange(e.target.value)}
            placeholder="ご要望やご質問がございましたらご記入ください（任意）"
            rows={3}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            disabled={loading}
          />
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex space-x-4">
        <button
          onClick={onCancel}
          disabled={loading}
          className="flex-1 px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          戻る
        </button>
        <button
          onClick={onConfirm}
          disabled={loading}
          className="flex-1 px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <div className="flex items-center justify-center">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
              予約中...
            </div>
          ) : (
            '予約を確定する'
          )}
        </button>
      </div>
    </div>
  );
};

export default BookingConfirmation;