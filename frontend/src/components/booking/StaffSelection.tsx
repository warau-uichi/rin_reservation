import React from 'react';
import { StaffList, StaffWithServices } from '../../api/model';

interface StaffSelectionProps {
  staff: (StaffList | StaffWithServices)[];
  selectedStaff: StaffList | null;
  onStaffSelect: (staff: StaffList | null) => void;
  loading?: boolean;
  optional?: boolean;
}

const StaffSelection: React.FC<StaffSelectionProps> = ({
  staff,
  selectedStaff,
  onStaffSelect,
  loading = false,
  optional = true
}) => {
  if (loading) {
    return (
      <div className="space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">スタッフを選択してください</h2>
        <div className="space-y-3">
          {[1, 2].map((i) => (
            <div key={i} className="animate-pulse">
              <div className="bg-gray-200 rounded-lg h-16"></div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-xl font-semibold text-gray-900">
          スタッフを選択してください
          {optional && <span className="text-sm text-gray-500 ml-2">（任意）</span>}
        </h2>
        {optional && (
          <p className="text-sm text-gray-600 mt-1">
            スタッフを指定しない場合は、空いているスタッフが自動で割り当てられます
          </p>
        )}
      </div>

      <div className="space-y-3">
        {optional && (
          <div
            className={`
              border rounded-lg p-4 cursor-pointer transition-all duration-200
              ${selectedStaff === null
                ? 'border-blue-500 bg-blue-50 ring-2 ring-blue-200'
                : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
              }
            `}
            onClick={() => onStaffSelect(null)}
          >
            <div className="flex justify-between items-center">
              <div>
                <h3 className="text-lg font-medium text-gray-900">指定なし</h3>
                <p className="text-sm text-gray-600">空いているスタッフが自動で割り当てられます</p>
              </div>
              {selectedStaff === null && (
                <div className="w-6 h-6 bg-blue-500 rounded-full flex items-center justify-center">
                  <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                </div>
              )}
            </div>
          </div>
        )}

        {staff.map((staffMember) => (
          <div
            key={staffMember.id}
            className={`
              border rounded-lg p-4 cursor-pointer transition-all duration-200
              ${selectedStaff?.id === staffMember.id
                ? 'border-blue-500 bg-blue-50 ring-2 ring-blue-200'
                : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
              }
            `}
            onClick={() => onStaffSelect({
              id: staffMember.id,
              name: staffMember.name,
              role: staffMember.role,
              is_active: staffMember.is_active
            })}
          >
            <div className="flex justify-between items-center">
              <div>
                <h3 className="text-lg font-medium text-gray-900">{staffMember.name}</h3>
                <p className="text-sm text-gray-600">
                  {staffMember.role === 'admin' ? '院長' : 'スタッフ'}
                </p>
              </div>
              {selectedStaff?.id === staffMember.id && (
                <div className="w-6 h-6 bg-blue-500 rounded-full flex items-center justify-center">
                  <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default StaffSelection;