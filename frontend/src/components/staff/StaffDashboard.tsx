import React from 'react';
import { useNavigate } from 'react-router-dom';
import { CalendarIcon, ClipboardDocumentListIcon, UserPlusIcon } from '@heroicons/react/24/outline';

interface QuickLink {
  title: string;
  description: string;
  icon: React.ComponentType<React.SVGProps<SVGSVGElement>>;
  action: () => string;
  actionLabel: string;
}

const quickLinks: QuickLink[] = [
  {
    title: '日別予約一覧',
    description: '本日の予約状況を素早く確認できます',
    icon: CalendarIcon,
    action: () => '/staff/schedule',
    actionLabel: '日別予約へ'
  },
  {
    title: '電話予約を登録',
    description: '顧客情報を確認して新しい予約を追加します',
    icon: ClipboardDocumentListIcon,
    action: () => '/staff/booking/new',
    actionLabel: '予約を作成'
  },
  {
    title: '顧客検索・登録',
    description: '既存顧客の検索や新規登録を行います',
    icon: UserPlusIcon,
    action: () => '/staff/customers',
    actionLabel: '顧客管理へ'
  }
];

const StaffDashboard: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="space-y-8">
      <section className="bg-white shadow rounded-lg p-6">
        <h2 className="text-2xl font-semibold text-gray-900">スタッフダッシュボード</h2>
        <p className="mt-2 text-gray-600">
          電話や来店での予約をスムーズに管理するための専用画面です。
          主要な機能へのショートカットや近日の予約状況をここから確認できます。
        </p>
      </section>

      <section className="grid grid-cols-1 gap-6 md:grid-cols-2 xl:grid-cols-3">
        {quickLinks.map((item) => (
          <div key={item.title} className="bg-white shadow rounded-lg p-6 flex flex-col">
            <div className="flex items-start space-x-4">
              <div className="flex-shrink-0 rounded-md bg-green-100 p-3">
                <item.icon className="h-6 w-6 text-green-600" />
              </div>
              <div>
                <h3 className="text-lg font-medium text-gray-900">{item.title}</h3>
                <p className="mt-2 text-sm text-gray-600">{item.description}</p>
              </div>
            </div>
            <div className="mt-6">
              <button
                type="button"
                onClick={() => navigate(item.action())}
                className="inline-flex items-center text-sm font-medium text-green-700 hover:text-green-900"
              >
                {item.actionLabel}
                <span aria-hidden> →</span>
              </button>
            </div>
          </div>
        ))}
      </section>

      <section className="bg-white shadow rounded-lg p-6">
        <h3 className="text-lg font-medium text-gray-900">近日の予約状況</h3>
        <p className="mt-2 text-sm text-gray-600">
          日別予約一覧機能が完成した際に、直近の予約サマリーをここに表示する予定です。
          予約統計やスタッフ別の対応状況など、ダッシュボードで確認したい情報をまとめていきます。
        </p>
        <div className="mt-4 border-2 border-dashed border-gray-200 rounded-lg p-6 text-center text-gray-400">
          近日の予約データのコンポーネントをここに配置してください。
        </div>
      </section>
    </div>
  );
};

export default StaffDashboard;
