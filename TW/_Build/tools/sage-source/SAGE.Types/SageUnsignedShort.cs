using System;

namespace SAGE.Types;

public class SageUnsignedShort : SageBase
{
	public const string DefaultValue = "0";

	public ushort Value => ushort.Parse(value);

	public SageUnsignedShort(string source)
	{
		RegEx = Constants.RegExUnsignedShort;
		setValue(source);
	}

	protected override string parseDefine(string source)
	{
		throw new NotImplementedException();
	}
}
