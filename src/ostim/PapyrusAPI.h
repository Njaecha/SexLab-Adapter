#pragma once

namespace PapyrusAPI
{
    bool Register(RE::BSScript::IVirtualMachine* a_vm);
}

namespace PapyrusLibrary
{
    bool Register(RE::BSScript::IVirtualMachine* a_vm);
}

namespace PapyrusMisc
{
    bool Register(RE::BSScript::IVirtualMachine* a_vm);
}
