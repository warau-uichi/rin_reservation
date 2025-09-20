import React, { useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { useV1BookingsList, useV1BookingsDestroy } from '../../api/generated';
import { BookingList as BookingListType } from '../../api/model';
import LoadingSpinner from './LoadingSpinner';
import ErrorDisplay from './ErrorDisplay';

const BookingList: React.FC = () => {
  const navigate = useNavigate();
  const cancelMutation = useV1BookingsDestroy();
  const [cancelError, setCancelError] = useState<string | null>(null);
  const [cancelSuccess, setCancelSuccess] = useState(false);

  const { 
    data: bookingsData, 
    isLoading, 
    error,
    refetch 
  } = useV1BookingsList();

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
  const formatTime = (dateTimeStr: string): string => {
    const date = new Date(dateTimeStr);
    const hours = date.getHours().toString().padStart(2, '0');
    const minutes = date.getMinutes().toString().padStart(2, '0');
    return `${hours}:${minutes}`;
  };

  // Get status display
  const getStatusDisplay = (status: string) => {
    switch (status) {
      case 'confirmed':
        return { text: '予約済み', className: 'bg-green-100 text-green-800' };
      case 'cancelled':
        return { text: 'キャンセル', className: 'bg-red-100 text-red-800' };
      case 'completed':
        return { text: '完了', className: 'bg-gray-100 text-gray-800' };
      default:
        return { text: status, className: 'bg-gray-100 text-gray-800' };
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">予約一覧</h2>
        <div className="flex items-center justify-center py-12">
          <LoadingSpinner size="lg" />
          <span className="ml-3 text-gray-600">予約情報を読み込んでいます...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">予約一覧</h2>
        <ErrorDisplay
          title="予約情報の取得に失敗しました"
          message="予約一覧を取得できませんでした。ネットワーク接続を確認して再試行してください。"
          onRetry={() => refetch()}
        />
      </div>
    );
  }

  const bookings = bookingsData?.results || [];
  const now = Date.now();

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold text-gray-900">予約一覧</h2>

      {cancelSuccess && (
        <div className="border border-blue-200 bg-blue-50 text-blue-800 px-4 py-2 rounded-md flex flex-wrap items-center gap-2">
          <span>キャンセルが完了しました。</span>
          <button
            type="button"
            onClick={() => navigate('/booking')}
            className="font-medium underline"
          >
            予約を取り直しますか？
          </button>
        </div>
      )}

      {bookings.length === 0 ? (
        <div className="text-center py-12">
          <div className="mx-auto flex items-center justify-center h-16 w-16 rounded-full bg-gray-100 mb-4">
            <svg className="h-8 w-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3a1 1 0 011-1h6a1 1 0 011 1v4h3a1 1 0 011 1v9a1 1 0 01-1 1H5a1 1 0 01-1-1V8a1 1 0 011-1h3z" />
            </svg>
          </div>
          <h3 className="text-lg font-medium text-gray-900 mb-2">予約がありません</h3>
          <p className="text-gray-600">まだ予約を取っていません。新しい予約を作成してみましょう。</p>
        </div>
      ) : (
        <div className="space-y-4">
          {cancelError && (
            <div className="border border-red-200 bg-red-50 text-red-700 px-4 py-2 rounded-md">
              {cancelError}
            </div>
          )}
          {bookings.map((booking: BookingListType) => {
            const statusDisplay = getStatusDisplay(booking.status || 'confirmed');
            const canCancel =
              booking.status === 'confirmed' && new Date(booking.start_time).getTime() > now;

            return (
              <div key={booking.id} className="bg-white border border-gray-200 rounded-lg p-6">
                <div className="flex justify-between items-start mb-4">
                  <div>
                    <h3 className="text-lg font-medium text-gray-900">
                      {booking.service_name}
                    </h3>
                    <p className="text-sm text-gray-600">
                      予約番号: {booking.id.slice(0, 8).toUpperCase()}
                    </p>
                  </div>
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${statusDisplay.className}`}>
                    {statusDisplay.text}
                  </span>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">日付</span>
                      <span className="text-sm font-medium">{formatDate(booking.start_time)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">時間</span>
                      <span className="text-sm font-medium">
                        {formatTime(booking.start_time)} - {formatTime(booking.end_time)}
                      </span>
                    </div>
                  </div>
                  
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">担当スタッフ</span>
                      <span className="text-sm font-medium">
                        {booking.staff_name || '自動割り当て'}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-sm text-gray-600">料金</span>
                      <span className="text-sm font-medium">
                        ¥{parseFloat(booking.service_price_at_booking).toLocaleString()}
                      </span>
                    </div>
                  </div>
                </div>
                <div className="mt-4 pt-4 border-t border-gray-200 flex space-x-3">
                  <button
                    onClick={() => navigate(`/bookings/${booking.id}`)}
                    className="text-sm font-medium text-blue-600 hover:text-blue-500"
                  >
                    詳細
                  </button>
                  {canCancel && (
                    <button
                      onClick={async () => {
                        if (!window.confirm('この予約をキャンセルしますか？')) return;
                        setCancelError(null);
                        setCancelSuccess(false);
                        try {
                          await cancelMutation.mutateAsync({ id: booking.id });
                          setCancelError(null);
                          setCancelSuccess(true);
                          refetch();
                        } catch (error) {
                          setCancelSuccess(false);
                          if (axios.isAxiosError(error) && error.response?.status === 400) {
                            setCancelError('キャンセル期限が過ぎているため、キャンセルできません。お手数ですが直接サロンまでご連絡ください。');
                          } else {
                            setCancelError('キャンセルに失敗しました。時間をおいて再度お試しください。');
                          }
                        }
                      }}
                      className="text-sm font-medium text-red-600 hover:text-red-500"
                    >
                      キャンセル
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default BookingList;
