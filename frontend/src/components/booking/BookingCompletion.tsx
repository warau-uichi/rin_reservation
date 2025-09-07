import React from 'react';
import { Booking } from '../../api/model';

interface BookingCompletionProps {
  booking: Booking;
  onNewBooking: () => void;
  onViewBookings: () => void;
}

const BookingCompletion: React.FC<BookingCompletionProps> = ({
  booking,
  onNewBooking,
  onViewBookings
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
  const formatTime = (dateTimeStr: string): string => {
    const date = new Date(dateTimeStr);
    const hours = date.getHours().toString().padStart(2, '0');
    const minutes = date.getMinutes().toString().padStart(2, '0');
    return `${hours}:${minutes}`;
  };

  return (
    <div className="space-y-6">
      {/* Success Icon and Message */}
      <div className="text-center">
        <div className="mx-auto flex items-center justify-center h-16 w-16 rounded-full bg-green-100 mb-4">
          <svg
            className="h-8 w-8 text-green-600"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M5 13l4 4L19 7"
            />
          </svg>
        </div>
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">
          予約が完了しました！
        </h2>
        <p className="text-gray-600">
          予約確認の詳細をご確認ください
        </p>
      </div>

      {/* Booking Details */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 space-y-4">
        <div className="border-b border-gray-200 pb-4">
          <h3 className="text-lg font-medium text-gray-900 mb-3">予約詳細</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-600">予約番号</span>
              <span className="font-mono text-sm font-medium">
                {booking.id.slice(0, 8).toUpperCase()}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">サービス</span>
              <span className="font-medium">{booking.service_name_at_booking}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">日付</span>
              <span className="font-medium">{formatDate(booking.start_time)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">時間</span>
              <span className="font-medium">
                {formatTime(booking.start_time)} - {formatTime(booking.end_time)}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">施術時間</span>
              <span className="font-medium">{booking.service_duration_at_booking}分</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">担当スタッフ</span>
              <span className="font-medium">
                {booking.staff?.name || '自動割り当て'}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">料金</span>
              <span className="font-medium text-lg">
                ¥{parseFloat(booking.service_price_at_booking).toLocaleString()}
              </span>
            </div>
          </div>
        </div>

        {booking.notes && (
          <div>
            <h4 className="text-sm font-medium text-gray-900 mb-2">備考</h4>
            <p className="text-sm text-gray-600 bg-gray-50 p-3 rounded">
              {booking.notes}
            </p>
          </div>
        )}
      </div>

      {/* Important Information */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex">
          <div className="flex-shrink-0">
            <svg
              className="h-5 w-5 text-blue-400"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                fillRule="evenodd"
                d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                clipRule="evenodd"
              />
            </svg>
          </div>
          <div className="ml-3">
            <h4 className="text-sm font-medium text-blue-800">
              ご来院について
            </h4>
            <div className="mt-2 text-sm text-blue-700">
              <ul className="list-disc list-inside space-y-1">
                <li>予約時間の5分前にお越しください</li>
                <li>初回の方は15分前にお越しください</li>
                <li>キャンセルは前日までにお願いします</li>
                <li>ご不明な点がございましたらお気軽にお問い合わせください</li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex space-x-4">
        <button
          onClick={onViewBookings}
          className="flex-1 px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
        >
          予約一覧を見る
        </button>
        <button
          onClick={onNewBooking}
          className="flex-1 px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
        >
          新しい予約を取る
        </button>
      </div>
    </div>
  );
};

export default BookingCompletion;