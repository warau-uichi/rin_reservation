import React, { useState } from 'react';
import axios from 'axios';
import { useNavigate, useParams } from 'react-router-dom';
import { useV1BookingsRetrieve, useV1BookingsDestroy } from '../../api/generated';
import { Booking } from '../../api/model';
import LoadingSpinner from './LoadingSpinner';
import ErrorDisplay from './ErrorDisplay';

const toDateTimeLocal = (iso: string) => {
  try {
    const d = new Date(iso);
    const tzOffset = d.getTimezoneOffset();
    const local = new Date(d.getTime() - tzOffset * 60000);
    return local.toISOString().slice(0, 16);
  } catch {
    return '';
  }
};

const BookingDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const { data, isLoading, error, refetch } = useV1BookingsRetrieve(id || '', {});
  const cancelMutation = useV1BookingsDestroy();

  const booking = data as unknown as Booking | undefined;

  const [showRebookBanner, setShowRebookBanner] = useState(false);
  const [cancelError, setCancelError] = useState<string | null>(null);

  const handleCancel = async () => {
    if (!id) return;
    if (!window.confirm('この予約をキャンセルしますか？')) return;
    setCancelError(null);
    try {
      await cancelMutation.mutateAsync({ id });
      await refetch();
      setShowRebookBanner(true);
    } catch (error) {
      setShowRebookBanner(false);
      if (axios.isAxiosError(error) && error.response?.status === 400) {
        setCancelError('キャンセル期限が過ぎているため、キャンセルできません。お手数ですが直接サロンまでご連絡ください。');
      } else {
        setCancelError('キャンセルに失敗しました。時間をおいて再度お試しください。');
      }
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <LoadingSpinner size="lg" />
        <span className="ml-3 text-gray-600">予約情報を読み込んでいます...</span>
      </div>
    );
  }

  if (error || !booking) {
    return (
      <ErrorDisplay
        title="予約情報の取得に失敗しました"
        message="予約情報を取得できませんでした。もう一度お試しください。"
        onRetry={() => refetch()}
      />
    );
  }

  const isBusy = cancelMutation.isPending;

  const startDisplay = toDateTimeLocal(booking.start_time).replace('T', ' ') || '-';
  const endDisplay = booking.end_time ? toDateTimeLocal(booking.end_time).replace('T', ' ') : '-';
  const statusLabel = (() => {
    switch (booking.status) {
      case 'confirmed':
        return '予約済み';
      case 'cancelled':
        return 'キャンセル済み';
      case 'completed':
        return '完了';
      default:
        return booking.status || '-';
    }
  })();

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {showRebookBanner && (
        <div className="bg-blue-50 border border-blue-200 text-blue-800 px-4 py-3 rounded-md">
          <button
            type="button"
            onClick={() => navigate('/booking')}
            className="font-medium underline"
          >
            予約を取り直しますか？
          </button>
        </div>
      )}
      <div className="bg-white rounded-lg p-6 shadow-sm space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">予約詳細</h2>

        <div className="grid grid-cols-1 gap-4">
          <div className="flex justify-between">
            <span className="text-gray-600">予約番号</span>
            <span className="font-mono text-sm">{booking.id}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">サービス</span>
            <span className="font-medium">{booking.service_name_at_booking}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">担当スタッフ</span>
            <span className="font-medium">{booking.staff?.name || '自動割り当て'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">料金</span>
            <span className="font-medium">¥{parseFloat(booking.service_price_at_booking).toLocaleString()}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">ステータス</span>
            <span className="font-medium">{statusLabel}</span>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4">
          <div className="flex justify-between">
            <span className="text-gray-600">開始日時</span>
            <span className="font-medium">{startDisplay}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">終了日時</span>
            <span className="font-medium">{endDisplay}</span>
          </div>
        </div>

        <div className="space-y-2">
          <span className="block text-sm font-medium text-gray-700">備考</span>
          <div className="mt-1 rounded-md border border-gray-200 bg-gray-50 p-3 text-sm text-gray-800 whitespace-pre-wrap min-h-[3rem]">
            {booking.notes ? booking.notes : '備考はありません。'}
          </div>
        </div>

        {cancelError && (
          <div className="text-sm text-red-600">
            {cancelError}
          </div>
        )}

        <div className="flex space-x-3">
          {booking.status === 'confirmed' && (
            <button
              onClick={handleCancel}
              disabled={isBusy}
              className="px-4 py-2 rounded-md text-white bg-red-600 hover:bg-red-700 disabled:opacity-50"
            >
              キャンセル
            </button>
          )}
          <button
            onClick={() => navigate('/bookings')}
            className="px-4 py-2 rounded-md border border-gray-300 bg-white hover:bg-gray-50"
          >
            戻る
          </button>
        </div>
      </div>
    </div>
  );
};

export default BookingDetail;
